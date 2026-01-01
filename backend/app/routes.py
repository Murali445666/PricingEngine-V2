from flask import Blueprint, request, jsonify
from backend.app.models import db, Contract
from backend.app.engine.rules_evaluator import RulesEvaluator

api = Blueprint('api', __name__)

@api.route('/price', methods=['POST'])
def price_claim():
    data = request.json
    contract_id = data.get('contract_id')
    claim_line = data.get('claim_line')

    if not contract_id or not claim_line:
        return jsonify({"error": "Missing contract_id or claim_line"}), 400

    # 1. Fetch the Contract (The "Binder")
    contract = Contract.query.get(contract_id)
    if not contract:
        return jsonify({"error": "Contract not found"}), 404

    # 2. Initialize the Engine
    evaluator = RulesEvaluator(db.session)

    # 3. Run the "Tree Walk" (The Engine handles the loops now)
    result = evaluator.evaluate_contract(claim_line, contract)

    return jsonify(result)