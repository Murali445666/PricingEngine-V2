from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.dialects.mysql import TINYINT
from datetime import datetime

db = SQLAlchemy()
MASTER_DB_SCHEMA = 'claim_pricing_master'

# ==========================================
# 1. CORE CONTRACT DOMAIN
# ==========================================

class Contract(db.Model):
    __tablename__ = 'cnt_contract'
    __table_args__ = {'schema': MASTER_DB_SCHEMA}
    
    contract_id = db.Column(db.String(50), primary_key=True)
    organization_id = db.Column(db.String(50), nullable=False)
    network_id = db.Column(db.String(50), nullable=False)
    name = db.Column(db.String(255), nullable=True)
    start_date = db.Column(db.Date, nullable=True)
    end_date = db.Column(db.Date, nullable=True)
    status = db.Column(db.String(20), default='DRAFT')

    # Relationships
    sections = db.relationship('ContractSection', backref='contract', lazy=True, order_by='ContractSection.priority')

class ContractSection(db.Model):
    __tablename__ = 'cnt_section'
    __table_args__ = {'schema': MASTER_DB_SCHEMA}

    section_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    contract_id = db.Column(db.String(50), db.ForeignKey(f'{MASTER_DB_SCHEMA}.cnt_contract.contract_id'))
    
    section_name = db.Column(db.String(100))
    priority = db.Column(db.Integer)
    interaction_type = db.Column(db.String(20)) # 'BASE', 'ADD'
    
    scope = db.relationship('SectionScope', backref='section', uselist=False, cascade="all, delete-orphan")
    policy = db.relationship('PricingPolicy', backref='section', uselist=False, cascade="all, delete-orphan")

class SectionScope(db.Model):
    __tablename__ = 'cnt_section_scope'
    __table_args__ = {'schema': MASTER_DB_SCHEMA}

    scope_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    section_id = db.Column(db.Integer, db.ForeignKey(f'{MASTER_DB_SCHEMA}.cnt_section.section_id'))
    scope_criteria = db.Column(db.JSON) 

class PricingPolicy(db.Model):
    __tablename__ = 'cnt_policy'
    __table_args__ = {'schema': MASTER_DB_SCHEMA}

    policy_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    section_id = db.Column(db.Integer, db.ForeignKey(f'{MASTER_DB_SCHEMA}.cnt_section.section_id'))
    
    policy_type = db.Column(db.String(50)) # e.g. 'RBRVS_CALC', 'DRG_BASE', 'PER_DIEM_TIERED'
    
    parameters = db.relationship('ContractParameter', backref='policy', lazy=True, cascade="all, delete-orphan")

class ContractParameter(db.Model):
    __tablename__ = 'cnt_parameter'
    __table_args__ = {'schema': MASTER_DB_SCHEMA}

    param_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    policy_id = db.Column(db.Integer, db.ForeignKey(f'{MASTER_DB_SCHEMA}.cnt_policy.policy_id'))
    
    param_key = db.Column(db.String(50))
    param_value = db.Column(db.String(100))
    data_type = db.Column(db.String(20))
    
    effective_start_date = db.Column(db.Date)
    effective_end_date = db.Column(db.Date)

# ==========================================
# 2. REFERENCE DOMAIN
# ==========================================

class RefOppsAddendumB(db.Model):
    __tablename__ = 'ref_opps_addendum_b'
    __table_args__ = {'schema': MASTER_DB_SCHEMA}
    addendum_id = db.Column(db.BigInteger, primary_key=True)
    hcpcs_code = db.Column(db.String(10), index=True)
    payment_rate = db.Column(db.Numeric(10, 2))

class RefPfsRbrvs(db.Model):
    __tablename__ = 'ref_pfs_rbrvs'
    __table_args__ = {'schema': MASTER_DB_SCHEMA}
    cpt_code = db.Column(db.String(10), primary_key=True)
    work_rvu = db.Column(db.Numeric(10, 4))
    pe_rvu = db.Column(db.Numeric(10, 4))
    mp_rvu = db.Column(db.Numeric(10, 4))
    conversion_factor = db.Column(db.Numeric(10, 4))

class RefGpci(db.Model):
    __tablename__ = 'ref_geo_gpci'
    __table_args__ = {'schema': MASTER_DB_SCHEMA}
    geo_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    locality_code = db.Column(db.String(10)) 
    description = db.Column(db.String(100))  
    gpci_work = db.Column(db.Numeric(6, 4))
    gpci_pe = db.Column(db.Numeric(6, 4))
    gpci_mp = db.Column(db.Numeric(6, 4))

# --- [NEW] DRG WEIGHTS FOR HOSPITAL PRICING ---
class RefDrgWeight(db.Model):
    __tablename__ = 'ref_drg_weight'
    __table_args__ = {'schema': MASTER_DB_SCHEMA}
    
    drg_code = db.Column(db.String(4), primary_key=True)
    weight = db.Column(db.Numeric(10, 4))

class RefRevCode(db.Model):
    __tablename__ = 'ref_rev_code'
    __table_args__ = {'schema': MASTER_DB_SCHEMA}
    rev_code = db.Column(db.String(4), primary_key=True)
    description = db.Column(db.String(255))
    effective_start_date = db.Column(db.Date)
    effective_end_date = db.Column(db.Date)

# ==========================================
# 3. LOGS & TRANSACTIONS
# ==========================================

class TxnClaimHeader(db.Model):
    __tablename__ = 'txn_claim_header'
    __table_args__ = {'schema': MASTER_DB_SCHEMA}
    claim_id = db.Column(db.String(50), primary_key=True)
    patient_id = db.Column(db.String(50))
    provider_id = db.Column(db.String(50))
    contract_id = db.Column(db.String(50))
    admission_date = db.Column(db.Date)
    bill_type = db.Column(db.String(4))
    total_billed_amount = db.Column(db.Numeric(15, 2))
    status = db.Column(db.String(20))

class TxnClaimLine(db.Model):
    __tablename__ = 'txn_claim_line'
    __table_args__ = {'schema': MASTER_DB_SCHEMA}
    claim_line_id = db.Column(db.Integer, primary_key=True)
    claim_id = db.Column(db.String(50))
    line_number = db.Column(db.Integer)
    rev_code = db.Column(db.String(4))
    hcpcs_code = db.Column(db.String(10))
    modifier_1 = db.Column(db.String(2))
    service_date = db.Column(db.Date)
    units = db.Column(db.Integer)
    billed_amount = db.Column(db.Numeric(15, 2))

class TxnPricingLog(db.Model):
    __tablename__ = 'txn_pricing_log'
    __table_args__ = {'schema': MASTER_DB_SCHEMA}
    log_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    claim_id = db.Column(db.String(50))
    line_number = db.Column(db.Integer)
    section_name = db.Column(db.String(100))
    step_name = db.Column(db.String(100))
    input_value = db.Column(db.String(255))
    operation = db.Column(db.String(50))
    output_value = db.Column(db.String(255))
    message = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)