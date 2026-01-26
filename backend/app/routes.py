from flask import Blueprint, jsonify, request
from backend.app.models import db, Contract, ContractSection, PricingPolicy, ContractParameter
from backend.app.engine.rules_evaluator import PricingEngine

api = Blueprint('api', __name__)

# --- 1. CONTRACT MANAGEMENT ---

@api.route('/contracts', methods=['GET'])
def get_contracts():
    contracts = Contract.query.all()
    return jsonify([{
        'contract_id': c.contract_id,
        'name': c.name,
        'status': c.status
    } for c in contracts])

@api.route('/contracts/<contract_id>', methods=['GET'])
def get_contract_details(contract_id):
    contract = Contract.query.get_or_404(contract_id)
    
    sections_data = []
    for section in contract.sections:
        params_data = []
        if section.policy:
            for p in section.policy.parameters:
                params_data.append({
                    "param_id": p.param_id,
                    "key": p.param_key,
                    "value": p.param_value,
                    "start_date": str(p.effective_start_date)
                })

        sections_data.append({
            "section_id": section.section_id,
            "name": section.section_name,
            "priority": section.priority,
            "interaction": section.interaction_type,
            "scope": section.scope.scope_criteria if section.scope else {},
            "policy": {
                "type": section.policy.policy_type if section.policy else "NONE",
                "params": params_data
            }
        })

    return jsonify({
        "contract_id": contract.contract_id,
        "name": contract.name,
        "sections": sections_data
    })

# --- 2. PARAMETER MANAGEMENT ---

@api.route('/parameters/<int:param_id>', methods=['PUT'])
def update_parameter(param_id):
    data = request.json
    param = ContractParameter.query.get_or_404(param_id)
    
    print(f"Updating Param {param_id}: {param.param_value} -> {data.get('value')}")
    
    if 'value' in data:
        param.param_value = str(data['value'])
        
    db.session.commit()
    return jsonify({"message": "Parameter updated", "new_value": param.param_value})

# --- 3. PRICING EXECUTION ---

@api.route('/price', methods=['POST'])
def calculate_price():
    data = request.json
    contract_id = data.get('contract_id')
    line_data = data.get('claim_line')
    
    engine = PricingEngine(db.session)
    result = engine.calculate_price(contract_id, line_data)
    
    return jsonify(result)

# --- 4. BATCH EXECUTION ---

@api.route('/batch-price', methods=['POST'])
def batch_price_claims():
    """
    Complex Batch Processor.
    Accepts: JSON list of claims.
    Returns: Processed results + Summary Stats.
    """
    data = request.json
    claims = data.get('claims', []) 
    
    results = []
    total_allowed = 0.0
    errors = 0
    
    # Instantiate Engine ONCE (Reuse DB session)
    engine = PricingEngine(db.session)
    
    print(f"--- STARTING BATCH FOR {len(claims)} CLAIMS ---")
    
    for claim in claims:
        c_id = claim.get('claim_id')
        contract_id = claim.get('contract_id')
        line_data = claim.get('line_data')
        
        try:
            # Execute Pricing
            price_result = engine.calculate_price(contract_id, line_data)
            allowed = price_result['allowed_amount']
            
            results.append({
                "claim_id": c_id,
                "status": "SUCCESS",
                "allowed": allowed,
                "method": price_result['pricing_method'],
                "trace": price_result['logs'] # <--- CHANGED TO RETURN FULL LIST
            })
            total_allowed += allowed
            
        except Exception as e:
            errors += 1
            results.append({
                "claim_id": c_id,
                "status": "ERROR",
                "message": str(e)
            })

    summary = {
        "processed_count": len(claims),
        "total_financial_impact": round(total_allowed, 2),
        "error_count": errors
    }
    
    return jsonify({"summary": summary, "details": results})