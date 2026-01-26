import requests
import json

url = 'http://127.0.0.1:5000/api/batch-price'

payload = {
    "claims": [
        # 1. PHYSICIAN (Add billed_amount to be safe)
        { "claim_id": "CLM_001", "contract_id": "101", "line_data": {"code": "99213", "zip_code": "15222", "billed_amount": 200.00} },
        
        # 2. HOSPITAL DRG
        { "claim_id": "CLM_002", "contract_id": "200", "line_data": {"bill_type": "111", "drg_code": "470", "billed_amount": 25000.00} },
        
        # 3. PSYCH PER DIEM
        { "claim_id": "CLM_003", "contract_id": "200", "line_data": {"rev_code": "0124", "units": 5, "billed_amount": 6000.00} },

        # 4. FALLBACK
        { "claim_id": "CLM_004", "contract_id": "101", "line_data": {"code": "UNKNOWN", "billed_amount": 500.00} }
    ]
}

print(f"Sending {len(payload['claims'])} claims to Batch Engine...")

try:
    response = requests.post(url, json=payload)
    data = response.json()
    
    print(f"\n--- BATCH SUMMARY: ${data['summary']['total_financial_impact']} ---\n")
    
    for res in data['details']:
        print(f"CLAIM: {res['claim_id']} | ALLOWED: ${res['allowed']}")
        print("TRACE LOGS:")
        # Print EVERY log line to debug the $0.00 issue
        if 'trace' in res and isinstance(res['trace'], str): # If old format
             print(f"  > {res['trace']}")
        elif 'trace' in res: # If full list (requires API update to return list, but let's see)
             print(f"  > {res['trace']}")
        else:
             print("  (No Trace Available)")
        print("-" * 40)

except Exception as e:
    print(f"Connection Failed: {e}")