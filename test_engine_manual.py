# test_engine_manual.py
from backend.app.engine.rules_evaluator import RulesEvaluator

# 1. MOCK DATA: Create a fake Claim Line (The "Input")
mock_claim_line = {
    "code": "99213",
    "category": "Office Visit",
    "rev_code": "510",
    "billed_amount": 200.00
}

# 2. MOCK DATA: Create fake Rules (The "Config")
# We use a simple class to mimic the SQLAlchemy model
class MockRule:
    def __init__(self, name, criteria, logic):
        self.rule_name = name
        self.filter_criteria = criteria
        self.pricing_logic = logic

# Rule A: Pays 150% of Medicare for Office Visits (99213)
rule_a = MockRule(
    name="Office Visit Premium",
    criteria={"code_list": ["99213", "99214"]},
    logic={"method": "RBRVS_CALC", "multiplier": 1.5, "base_rvu_value": 75.00}
)

# Rule B: Pays Flat $500 for MRI (Should NOT match)
rule_b = MockRule(
    name="MRI Flat Rate",
    criteria={"code_list": ["70551"]},
    logic={"method": "FLAT_RATE", "amount": 500.00}
)

# 3. RUN THE TEST
evaluator = RulesEvaluator()

print(f"--- Testing Claim Line: {mock_claim_line['code']} ---")

# Test Rule A
match_a = evaluator.match_rule(mock_claim_line, rule_a)
if match_a:
    price = evaluator.calculate_price(mock_claim_line, rule_a)
    print(f"✅ MATCHED Rule: {rule_a.rule_name}")
    print(f"   Calculated Price: ${price:.2f}")
else:
    print(f"❌ DID NOT MATCH Rule: {rule_a.rule_name}")

# Test Rule B
match_b = evaluator.match_rule(mock_claim_line, rule_b)
if match_b:
    price = evaluator.calculate_price(mock_claim_line, rule_b)
    print(f"✅ MATCHED Rule: {rule_b.rule_name}")
else:
    print(f"❌ CORRECTLY SKIPPED Rule: {rule_b.rule_name}")