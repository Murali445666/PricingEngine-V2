from backend.app import create_app
from backend.app.models import db, Contract
from backend.app.engine.rules_evaluator import PricingEngine

app = create_app()

with app.app_context():
    print("\n========== DIAGNOSTIC START ==========")
    
    # 1. Check Database Health
    c101 = Contract.query.get('101')
    c200 = Contract.query.get('200')
    
    if not c101:
        print("❌ CRITICAL: Contract 101 (Physician) is MISSING from DB.")
    else:
        print(f"✅ Database: Found Contract 101 ({len(c101.sections)} sections)")

    if not c200:
        print("❌ CRITICAL: Contract 200 (Hospital) is MISSING from DB.")
    else:
        print(f"✅ Database: Found Contract 200 ({len(c200.sections)} sections)")

    # 2. Run Engine Directly (No HTTP)
    engine = PricingEngine(db.session)
    
    print("\n--- TEST 1: PHYSICIAN CLAIM (99213) ---")
    # This should trigger Medicare RBRVS
    result = engine.calculate_price('101', {"code": "99213", "zip_code": "15222"})
    print(f"Allowed: ${result['allowed_amount']}")
    print("LOGS:")
    for log in result['logs']:
        print(f"  {log}")

    print("\n--- TEST 2: FALLBACK CLAIM (Unknown Code) ---")
    # This should trigger Percent of Billed (45% of 500 = 225)
    result = engine.calculate_price('101', {"code": "UNKNOWN", "billed_amount": 500.00})
    print(f"Allowed: ${result['allowed_amount']}")
    print("LOGS:")
    for log in result['logs']:
        print(f"  {log}")

    print("\n========== DIAGNOSTIC END ==========")