from backend.app import create_app
from backend.app.models import db, Contract, ContractSection, SectionScope, PricingPolicy, ContractParameter, RefPfsRbrvs, RefGpci, RefDrgWeight
from sqlalchemy import text
from datetime import date

app = create_app()

with app.app_context():
    print("--- STARTING PHASE 3.5 DATA SEED (NUCLEAR OPTION) ---")
    
    # 1. NUCLEAR CLEANUP
    print("1. Disabling Safety Checks...")
    db.session.execute(text('SET FOREIGN_KEY_CHECKS = 0'))
    db.session.commit() # <--- FORCE COMMIT

    print("2. Destroying Zombie Tables...")
    # Explicitly drop the table causing the error
    db.session.execute(text('DROP TABLE IF EXISTS cnt_contract_line'))
    db.session.commit() # <--- FORCE COMMIT
    
    print("3. Wiping Database...")
    db.drop_all()
    db.create_all()
    
    print("4. Re-enabling Safety Checks...")
    db.session.execute(text('SET FOREIGN_KEY_CHECKS = 1'))
    db.session.commit() # <--- FORCE COMMIT

    # 2. REFERENCE DATA
    print("5. Seeding Reference Data...")
    db.session.add(RefPfsRbrvs(cpt_code='99213', work_rvu=0.97, pe_rvu=1.02, mp_rvu=0.09, conversion_factor=32.74))
    db.session.add(RefGpci(locality_code='01', description='Pittsburgh', gpci_work=1.000, gpci_pe=0.966, gpci_mp=0.519))
    db.session.add(RefDrgWeight(drg_code='470', weight=2.0500))
    db.session.add(RefDrgWeight(drg_code='190', weight=0.9800))
    db.session.commit()

    # 3. CONTRACT 101: DOCTOR
    print("6. Creating Contract 101...")
    c1 = Contract(contract_id='101', organization_id='AHN', network_id='COMMERCIAL', name='AHN Physician Master', status='ACTIVE')
    db.session.add(c1)
    db.session.commit()

    # --- Section 1: Medicare RBRVS ---
    sec_base = ContractSection(contract_id='101', section_name='Medicare RBRVS', priority=1, interaction_type='BASE')
    db.session.add(sec_base)
    db.session.flush() # <--- FORCE ID
    
    db.session.add(SectionScope(section_id=sec_base.section_id, scope_criteria={"code": "99213"}))
    pol_base = PricingPolicy(section_id=sec_base.section_id, policy_type='RBRVS_CALC')
    db.session.add(pol_base)
    db.session.flush() # <--- FORCE ID
    
    db.session.add(ContractParameter(policy_id=pol_base.policy_id, param_key='multiplier', param_value='1.20', effective_start_date=date(2026, 1, 1)))

    # --- Section 2: Fallback ---
    sec_fall = ContractSection(contract_id='101', section_name='Fallback', priority=99, interaction_type='BASE')
    db.session.add(sec_fall)
    db.session.flush() 
    
    db.session.add(SectionScope(section_id=sec_fall.section_id, scope_criteria={}))
    pol_fall = PricingPolicy(section_id=sec_fall.section_id, policy_type='PERCENT_OF_BILLED')
    db.session.add(pol_fall)
    db.session.flush()
    
    db.session.add(ContractParameter(policy_id=pol_fall.policy_id, param_key='percentage', param_value='0.45', effective_start_date=date(2026, 1, 1)))
    db.session.commit()

    # 4. CONTRACT 200: HOSPITAL
    print("7. Creating Contract 200...")
    c2 = Contract(contract_id='200', organization_id='AHN_AGH', network_id='HOSPITAL', name='AHN AGH Facility', status='ACTIVE')
    db.session.add(c2)
    db.session.commit()

    # --- Section 1: Inpatient DRG ---
    sec_drg = ContractSection(contract_id='200', section_name='Inpatient DRG', priority=1, interaction_type='BASE')
    db.session.add(sec_drg)
    db.session.flush()
    
    db.session.add(SectionScope(section_id=sec_drg.section_id, scope_criteria={"bill_type": "111"}))
    pol_drg = PricingPolicy(section_id=sec_drg.section_id, policy_type='DRG_BASE')
    db.session.add(pol_drg)
    db.session.flush()
    
    db.session.add(ContractParameter(policy_id=pol_drg.policy_id, param_key='base_rate', param_value='6500.00', effective_start_date=date(2026, 1, 1)))

    # --- Section 2: Psych Per Diem ---
    sec_pd = ContractSection(contract_id='200', section_name='Psych Per Diem', priority=2, interaction_type='BASE')
    db.session.add(sec_pd)
    db.session.flush()
    
    db.session.add(SectionScope(section_id=sec_pd.section_id, scope_criteria={"rev_code": "0124"}))
    pol_pd = PricingPolicy(section_id=sec_pd.section_id, policy_type='PER_DIEM_TIERED')
    db.session.add(pol_pd)
    db.session.flush()
    
    db.session.add(ContractParameter(policy_id=pol_pd.policy_id, param_key='tier_1_limit', param_value='3', effective_start_date=date(2026, 1, 1)))
    db.session.add(ContractParameter(policy_id=pol_pd.policy_id, param_key='tier_1_rate', param_value='1200.00', effective_start_date=date(2026, 1, 1)))
    db.session.add(ContractParameter(policy_id=pol_pd.policy_id, param_key='tier_2_rate', param_value='800.00', effective_start_date=date(2026, 1, 1)))
    
    db.session.commit()
    print("--- SEED COMPLETE ---")