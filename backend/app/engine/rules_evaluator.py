from backend.app.models import RefOppsAddendumB, RefDrugPricing, RefPfsRbrvs, TxnPricingLog
from sqlalchemy import and_

class RulesEvaluator:
    def __init__(self, db_session):
        self.db_session = db_session
        self.log_entries = []

    def evaluate_contract(self, claim_line, contract):
        """
        Main entry point.
        Matches a claim line to a Contract Line and calculates price.
        """
        self.log_entries = []
        cpt_code = claim_line.get('code')
        rev_code = claim_line.get('rev_code')
        billed_amount = float(claim_line.get('billed_amount', 0))

        # 1. Find the matching Contract Line
        #    We look for a line where the code fits in the range, or matches explicitly.
        matched_line = self._find_matching_line(contract, cpt_code, rev_code)

        if not matched_line:
            self._log(claim_line, "No matching contract line found. Denied/Zero Pay.")
            return {
                "allowed_amount": 0.0,
                "pricing_method": "NONE",
                "logs": self.log_entries
            }

        # 2. Calculate Price based on the Line's method
        method = matched_line.payment_method
        final_price = 0.0

        if method == 'FLAT_RATE':
            final_price = float(matched_line.flat_rate or 0)
            self._log(claim_line, f"Applied Flat Rate: ${final_price}")

        elif method == 'PERCENT_OF_BILLED':
            percent = float(matched_line.percentage or 0)
            final_price = billed_amount * (percent / 100.0)
            self._log(claim_line, f"Applied {percent}% of Billed (${billed_amount}): ${final_price}")

        elif method == 'OPPS_LOOKUP':
            final_price = self._calculate_opps(cpt_code)
            self._log(claim_line, f"OPPS Lookup for {cpt_code}: ${final_price}")

        elif method == 'RBRVS_CALC':
            final_price = self._calculate_rbrvs(cpt_code)
            self._log(claim_line, f"RBRVS Calculation for {cpt_code}: ${final_price}")

        else:
            self._log(claim_line, f"Unknown pricing method: {method}")

        # 3. Save Logs (Optional, usually you'd commit this to TxnPricingLog)
        # for entry in self.log_entries:
        #     self.db_session.add(entry)
        # self.db_session.commit()

        return {
            "allowed_amount": round(final_price, 2),
            "pricing_method": method,
            "contract_line_id": matched_line.line_id,
            # FIXED: Use 'message' to match the database column
            "logs": [l.message for l in self.log_entries] 
        }

    def _find_matching_line(self, contract, cpt, rev):
        """
        UPDATED LOGIC: Three-Pass Search.
        Pass 1: Exact Code Match (Highest Priority)
        Pass 2: Smart Service Type Match (via Revenue Code Lookup)
        Pass 3: Generic Catch-All (Lowest Priority)
        """
        
        # --- PASS 1: Specific Code Match ---
        # Checks if the contract has a line specifically for '99213', '71045', etc.
        for line in contract.lines:
            if line.code_range_start and line.code_range_start == cpt:
                return line
        
        # --- PASS 2: Smart Service Type Match (NEW) ---
        # 1. Ask the DB: "What is Rev Code 0320?" -> Returns "Radiology"
        derived_service_type = self._map_rev_code_to_type(rev)
        
        # 2. Look for a contract line for "Radiology"
        if derived_service_type:
            for line in contract.lines:
                if line.service_type == derived_service_type and not line.code_range_start:
                    return line

        # --- PASS 3: Generic / Catch-All ---
        # If nothing else matched, is there a global fallback rule?
        for line in contract.lines:
            if not line.code_range_start and not line.service_type:
                return line
                
        return None

    def _map_rev_code_to_type(self, rev_code):
        """ 
        Queries the Reference Table to find the category (Service Type).
        """
        if not rev_code:
            return None

        # Import locally to avoid circular import issues at top of file
        from backend.app.models import RefRevCode 
        
        # Query the DB
        mapping = self.db_session.query(RefRevCode).filter_by(rev_code=rev_code).first()
        
        if mapping:
            # If you ran the 'Sophisticated' SQL (Option A/B), use major_category
            if hasattr(mapping, 'major_category') and mapping.major_category:
                return mapping.major_category
            
            # Fallback for the old table structure
            if hasattr(mapping, 'category') and mapping.category:
                return mapping.category
            
        return None # No mapping found
    def _calculate_opps(self, cpt):
        """ Lookup Medicare OPPS Rate """
        row = self.db_session.query(RefOppsAddendumB).filter_by(hcpcs_code=cpt).first()
        if row and row.payment_rate:
            return float(row.payment_rate)
        return 0.0

    def _calculate_rbrvs(self, cpt):
        """ Lookup Medicare Physician Fee Schedule """
        row = self.db_session.query(RefPfsRbrvs).filter_by(cpt_code=cpt).first()
        if row:
            # Simple formula: (Work + PE + MP) * Conversion Factor
            # In real life, GPCI adjustments apply here.
            total_rvu = float(row.work_rvu or 0) + float(row.pe_rvu or 0) + float(row.mp_rvu or 0)
            return total_rvu * float(row.conversion_factor or 32.00) 
        return 0.0

    def _log(self, claim_line, message):
        """ Helper to create log entries """
        # print(f"[DEBUG] {message}") 
        entry = TxnPricingLog(
            claim_id="TEMP", # We'd use real ID in production
            line_number=claim_line.get('line_number', 1),
            message=message
        )
        self.log_entries.append(entry)