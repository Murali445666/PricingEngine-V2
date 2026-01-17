from flask import Blueprint, request, jsonify
from backend.app.models import db, Contract, ContractLine, RefRevCode
from backend.app.engine.rules_evaluator import RulesEvaluator
import uuid

api = Blueprint('api', __name__)

# --- EXISTING PRICING ENDPOINT ---
@api.route('/price', methods=['POST'])
def price_claim():
    data = request.get_json()
    contract_id = data.get('contract_id')
    claim_line = data.get('claim_line')

    if not contract_id or not claim_line:
        return jsonify({"error": "Missing contract_id or claim_line"}), 400

    contract = Contract.query.get(contract_id)
    if not contract:
        return jsonify({"error": "Contract not found"}), 404

    evaluator = RulesEvaluator(db.session)
    result = evaluator.evaluate_contract(claim_line, contract)
    return jsonify(result)

# --- NEW MANAGEMENT ENDPOINTS (For React UI) ---

@api.route('/contracts', methods=['GET'])
def get_contracts():
    """List all contracts for the dashboard"""
    contracts = Contract.query.all()
    result = []
    for c in contracts:
        result.append({
            "contract_id": c.contract_id,
            "name": c.name,
            "network_id": c.network_id,
            "status": c.status
        })
    return jsonify(result)

@api.route('/contracts/<contract_id>', methods=['GET'])
def get_contract_details(contract_id):
    """Get a single contract and its lines"""
    c = Contract.query.get_or_404(contract_id)
    
    lines_data = []
    for line in c.lines:
        lines_data.append({
            "line_id": line.line_id,
            "service_type": line.service_type,
            "code_range_start": line.code_range_start,
            "payment_method": line.payment_method,
            "percentage": float(line.percentage) if line.percentage else None,
            "flat_rate": float(line.flat_rate) if line.flat_rate else None
        })

    return jsonify({
        "contract_id": c.contract_id,
        "name": c.name,
        "organization_id": c.organization_id,
        "network_id": c.network_id,
        "lines": lines_data
    })

@api.route('/contracts', methods=['POST'])
def create_contract():
    """Create a new Contract + Lines"""
    data = request.json
    
    # 1. Create Parent Contract
    new_contract = Contract(
        contract_id=data.get('contract_id'),
        organization_id=data.get('organization_id'),
        network_id=data.get('network_id'),
        name=data.get('name'),
        status='ACTIVE'
    )
    db.session.add(new_contract)

    # 2. Create Children (Lines)
    for line_data in data.get('lines', []):
        new_line = ContractLine(
            contract_id=new_contract.contract_id,
            line_number=line_data.get('line_number', 1),
            service_type=line_data.get('service_type'),
            code_range_start=line_data.get('code_range_start'),
            payment_method=line_data.get('payment_method'),
            percentage=line_data.get('percentage'),
            flat_rate=line_data.get('flat_rate')
        )
        db.session.add(new_line)

    try:
        db.session.commit()
        return jsonify({"message": "Contract Created Successfully"}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500
    

# --- PARAMETER MANAGEMENT ENDPOINTS (PRD Section 11.4) ---

@api.route('/contract_lines/<int:line_id>', methods=['PUT'])
def update_contract_line(line_id):
    """
    Updates a specific pricing parameter (e.g. percentage or flat_rate)
    for a single contract line.
    """
    data = request.json
    line = ContractLine.query.get_or_404(line_id)

    # Log the change (Audit Trail precursor)
    print(f"Updating Line {line_id}: OLD %={line.percentage} -> NEW %={data.get('percentage')}")

    # Update fields if provided
    if 'percentage' in data:
        line.percentage = data['percentage']
    
    if 'flat_rate' in data:
        line.flat_rate = data['flat_rate']
        
    if 'payment_method' in data:
        line.payment_method = data['payment_method']

    try:
        db.session.commit()
        return jsonify({
            "message": "Parameter updated successfully",
            "line_id": line.line_id,
            "new_percentage": str(line.percentage)
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500