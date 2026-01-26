from backend.app.models import Contract, ContractSection, RefOppsAddendumB, RefPfsRbrvs, RefGpci, RefDrgWeight
from datetime import datetime
from sqlalchemy import text

class PricingEngine:
    def __init__(self, db_session):
        self.db = db_session
        self.logs = []

    def calculate_price(self, contract_id, claim_line_data):
        self.logs = [] # Reset logs
        self.log("INIT", f"Pricing Claim Line. Contract: {contract_id}")

        # 1. Fetch Contract
        contract = Contract.query.get(contract_id)
        if not contract:
            self.log("ERROR", f"Contract {contract_id} not found in DB")
            return {"allowed_amount": 0.0, "pricing_method": "ERROR", "logs": self.logs}

        # 2. Context
        context = {
            "base_price_set": False, 
            "total_allowed": 0.0,
            "stop_processing": False
        }

        # 3. Waterfall Loop
        for section in contract.sections:
            if context["stop_processing"]:
                break

            # Skip lower priority BASE rules if we already have a price
            if section.interaction_type == "BASE" and context["base_price_set"]:
                continue

            # --- CRASH FIX START ---
            # Safely get policy type for logging
            pol_type = section.policy.policy_type if section.policy else "MISSING_POLICY"
            self.log("SECTION_EVAL", f"Checking Section: '{section.section_name}' (Type: {pol_type})")
            
            if not section.policy:
                self.log("WARN", "Skipping section because it has no Pricing Policy attached.")
                continue
            # --- CRASH FIX END ---

            # 4. Scope Check
            is_match, reason = self._check_scope(section.scope, claim_line_data)
            if is_match:
                self.log("SCOPE_MATCH", "Criteria met. Executing Policy...")
                self._execute_policy(section, claim_line_data, context)
            else:
                self.log("SCOPE_SKIP", f"Skipping. Reason: {reason}")

        result = {
            "allowed_amount": round(context["total_allowed"], 2),
            "pricing_method": "HYBRID_HIERARCHY",
            "logs": self.logs
        }
        return result

    def _check_scope(self, scope_obj, line_data):
        if not scope_obj or not scope_obj.scope_criteria:
            return True, "No Scope Defined (Matches All)"
        
        criteria = scope_obj.scope_criteria
        
        # Debug helper
        def clean(val): return str(val).strip() if val is not None else ""

        # Code Match
        if "code" in criteria:
            if clean(line_data.get("code")) != clean(criteria["code"]):
                return False, f"Code Mismatch ({clean(line_data.get('code'))} != {clean(criteria['code'])})"

        # Bill Type Match
        if "bill_type" in criteria:
            if clean(line_data.get("bill_type")) != clean(criteria["bill_type"]):
                return False, f"Bill Type Mismatch ({clean(line_data.get('bill_type'))} != {clean(criteria['bill_type'])})"

        # Rev Code Match
        if "rev_code" in criteria:
             if clean(line_data.get("rev_code")) != clean(criteria["rev_code"]):
                return False, f"Rev Code Mismatch ({clean(line_data.get('rev_code'))} != {clean(criteria['rev_code'])})"

        return True, "Match"

    def _execute_policy(self, section, line_data, context):
        policy = section.policy
        if not policy: return

        params = {p.param_key: p.param_value for p in policy.parameters}
        calc_amt = 0.0
        success = False

        # --- STRATEGY: MEDICARE RBRVS ---
        if policy.policy_type == "RBRVS_CALC":
            code = line_data.get("code")
            gpci_loc = '01' 
            
            rvu = RefPfsRbrvs.query.get(code)
            gpci = RefGpci.query.filter_by(locality_code=gpci_loc).first()

            if not rvu: self.log("DATA_MISSING", f"No RVUs found for Code {code}")
            if not gpci: self.log("DATA_MISSING", f"No GPCI found for Locality {gpci_loc}")

            if rvu and gpci:
                w = float(rvu.work_rvu) * float(gpci.gpci_work)
                pe = float(rvu.pe_rvu) * float(gpci.gpci_pe)
                mp = float(rvu.mp_rvu) * float(gpci.gpci_mp)
                cf = float(rvu.conversion_factor)
                medicare_rate = (w + pe + mp) * cf
                multiplier = float(params.get("multiplier", "1.0"))
                calc_amt = medicare_rate * multiplier
                success = True
                self.log("CALC_SUCCESS", f"RBRVS Base: ${medicare_rate:.2f} * {multiplier}")

        # --- STRATEGY: DRG BASE ---
        elif policy.policy_type == "DRG_BASE":
            drg = line_data.get("drg_code")
            base = float(params.get("base_rate", "0.0"))
            weight_entry = RefDrgWeight.query.get(drg)
            
            if weight_entry:
                weight = float(weight_entry.weight)
                calc_amt = base * weight
                success = True
                self.log("CALC_SUCCESS", f"DRG {drg} Weight {weight} * Base ${base}")
            else:
                self.log("DATA_MISSING", f"No Weight found for DRG {drg}")

        # --- STRATEGY: PER DIEM ---
        elif policy.policy_type == "PER_DIEM_TIERED":
            days = int(line_data.get("units", 1))
            t1_lim = int(params.get("tier_1_limit", "0"))
            t1_rate = float(params.get("tier_1_rate", "0.0"))
            t2_rate = float(params.get("tier_2_rate", "0.0"))
            
            d1 = min(days, t1_lim)
            d2 = max(0, days - t1_lim)
            calc_amt = (d1 * t1_rate) + (d2 * t2_rate)
            success = True
            self.log("CALC_SUCCESS", f"Per Diem: {d1} days @ ${t1_rate} + {d2} days @ ${t2_rate}")

        # --- STRATEGY: PERCENT OF BILLED ---
        elif policy.policy_type == "PERCENT_OF_BILLED":
            billed = float(line_data.get("billed_amount", 0.0))
            pct = float(params.get("percentage", "0.50")) 
            calc_amt = billed * pct
            success = True
            self.log("CALC_SUCCESS", f"Fallback: ${billed} * {pct}")
        
        # --- STRATEGY: FLAT ADD ON ---
        elif policy.policy_type == "FLAT_ADD_ON":
            calc_amt = float(params.get("amount", "0.0"))
            success = True
            self.log("CALC_SUCCESS", f"Flat Add-on: ${calc_amt}")

        # --- AGGREGATION ---
        if success:
            if section.interaction_type == "BASE":
                context["total_allowed"] = calc_amt
                context["base_price_set"] = True 
                self.log("PRICE_UPDATE", f"Base Price Set to ${calc_amt:.2f}")
            elif section.interaction_type == "ADD":
                context["total_allowed"] += calc_amt
                self.log("PRICE_UPDATE", f"Added ${calc_amt:.2f}")
    
    def log(self, step, message):
        self.logs.append(f"[{datetime.now().strftime('%H:%M:%S')}] [{step}] {message}")