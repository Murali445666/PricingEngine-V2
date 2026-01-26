from backend.app import create_app
from backend.app.models import Contract, ContractSection, PricingPolicy, ContractParameter

app = create_app()

with app.app_context():
    print("--- 1. CHECKING CONTRACTS ---")
    contracts = Contract.query.all()
    for c in contracts:
        print(f"Contract: {c.name} (ID: {c.contract_id})")
        
        print(f"\n--- 2. CHECKING SECTIONS (The Waterfall) ---")
        # Notice we are sorting by priority automatically
        for section in c.sections:
            print(f"  [Priority {section.priority}] Section: {section.section_name}")
            print(f"    - Logic: {section.interaction_type}")
            
            # Check Scope
            if section.scope:
                print(f"    - Scope: {section.scope.scope_criteria}")
            
            # Check Policy
            if section.policy:
                print(f"    - Policy: {section.policy.policy_type}")
                for p in section.policy.parameters:
                    print(f"      * Param: {p.param_key} = {p.param_value}")
            print("-" * 30)