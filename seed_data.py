from backend.app import create_app
from backend.app.models import db, Contract, PricingRule, RefPfsRbrvs
from datetime import date

app = create_app()

with app.app_context():
    print("🌱 Seeding Data...")

    # 1. Clear existing data (Optional: for fresh starts)
    db.drop_all()
    db.create_all()

    # 2. Create Reference Data (The CMS Standard)
    # Adding a fake RBRVS rate for CPT 99213
    rbrvs_99213 = RefPfsRbrvs(
        hcpcs_code="99213",
        year=2025,
        work_rvu=1.00,
        pe_rvu=1.00,
        mp_rvu=0.10,
        conversion_factor=35.00 
    )
    db.session.add(rbrvs_99213)

    # 3. Create a Contract
    contract = Contract(
        payer_org_id=101,
        provider_org_id=202,
        contract_name="BlueCross General Hospital 2025",
        start_date=date(2025, 1, 1),
        end_date=date(2025, 12, 31)
    )
    db.session.add(contract)
    db.session.commit() # Commit to get the ID

    # 4. Create a Pricing Rule (The Logic)
    # Rule: Pay 120% of Medicare for Office Visits
    rule = PricingRule(
        contract_id=contract.contract_id,
        rule_name="120% Medicare for Office Visits",
        rule_type="FEE_SCHEDULE",
        filter_criteria={
            "code_list": ["99213"]
        },
        pricing_logic={
            "method": "RBRVS_CALC",
            "base_rvu_value": 73.5, # (1.0+1.0+0.1) * 35.0 = 73.5 (Simplified pre-calc for demo)
            "multiplier": 1.2
        }
    )
    db.session.add(rule)
    db.session.commit()

    print("✅ Data Seeded! You have 1 Contract and 1 Rule.")