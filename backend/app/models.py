from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.dialects.mysql import TINYINT
from datetime import datetime

db = SQLAlchemy()

# ---------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------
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

    lines = db.relationship('ContractLine', backref='contract', lazy=True)

class ContractLine(db.Model):
    __tablename__ = 'cnt_contract_line'
    __table_args__ = {'schema': MASTER_DB_SCHEMA}

    line_id = db.Column(db.Integer, primary_key=True)
    contract_id = db.Column(db.String(50), db.ForeignKey(f'{MASTER_DB_SCHEMA}.cnt_contract.contract_id'))
    line_number = db.Column(db.Integer)
    service_type = db.Column(db.String(50))
    code_range_start = db.Column(db.String(20))
    code_range_end = db.Column(db.String(20))
    payment_method = db.Column(db.String(50))
    percentage = db.Column(db.Numeric(10, 2))
    flat_rate = db.Column(db.Numeric(15, 2))
    effective_start_date = db.Column(db.Date)

class ConfigPricingRules(db.Model):
    __tablename__ = 'config_pricing_rules'
    __table_args__ = {'schema': MASTER_DB_SCHEMA}

    rule_id = db.Column(db.Integer, primary_key=True)
    rule_name = db.Column(db.String(100))
    priority = db.Column(db.Integer)
    contract_id = db.Column(db.Integer)
    rev_code_pattern = db.Column(db.String(10))
    methodology = db.Column(db.String(50))
    is_active = db.Column(TINYINT(1))

# ==========================================
# 2. ORGANIZATION / NETWORK
# ==========================================

class Organization(db.Model):
    __tablename__ = 'org_organization'
    __table_args__ = {'schema': MASTER_DB_SCHEMA}

    organization_id = db.Column(db.String(50), primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    type = db.Column(db.String(50))
    tax_id = db.Column(db.String(50))

class Network(db.Model):
    __tablename__ = 'net_network'
    __table_args__ = {'schema': MASTER_DB_SCHEMA}

    network_id = db.Column(db.String(50), primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    payer_entity = db.Column(db.String(255))

class Patient(db.Model):
    __tablename__ = 'org_patient'
    __table_args__ = {'schema': MASTER_DB_SCHEMA}

    patient_id = db.Column(db.String(50), primary_key=True)
    first_name = db.Column(db.String(100))
    last_name = db.Column(db.String(100))
    dob = db.Column(db.Date)
    gender = db.Column(db.String(1))
    subscriber_id = db.Column(db.String(50))
    zip_code = db.Column(db.String(10))

# ==========================================
# 3. REFERENCE DOMAIN (UPDATED)
# ==========================================

class RefOppsAddendumB(db.Model):
    __tablename__ = 'ref_opps_addendum_b'
    __table_args__ = {'schema': MASTER_DB_SCHEMA}

    addendum_id = db.Column(db.BigInteger, primary_key=True)
    hcpcs_code = db.Column(db.String(10), index=True)
    effective_start_date = db.Column(db.Date, nullable=False)
    effective_end_date = db.Column(db.Date, nullable=False)
    status_indicator = db.Column(db.String(2), nullable=False)
    apc_id = db.Column(db.String(10))
    relative_weight = db.Column(db.Numeric(10, 4))
    payment_rate = db.Column(db.Numeric(10, 2))
    copay_amount = db.Column(db.Numeric(10, 2))
    description = db.Column(db.String(255))
    change_flag = db.Column(db.String(2))

class RefPfsRbrvs(db.Model):
    __tablename__ = 'ref_pfs_rbrvs'
    __table_args__ = {'schema': MASTER_DB_SCHEMA}

    cpt_code = db.Column(db.String(10), primary_key=True)
    work_rvu = db.Column(db.Numeric(10, 4))
    pe_rvu = db.Column(db.Numeric(10, 4))
    mp_rvu = db.Column(db.Numeric(10, 4))
    conversion_factor = db.Column(db.Numeric(10, 4))

class RefDrugPricing(db.Model):
    __tablename__ = 'ref_drug_pricing'
    __table_args__ = {'schema': MASTER_DB_SCHEMA}

    price_id = db.Column(db.BigInteger, primary_key=True)
    hcpcs_code = db.Column(db.String(10))
    ndc_code = db.Column(db.String(11))
    price_type = db.Column(db.String(10))
    unit_price = db.Column(db.Numeric(12, 4))
    package_size = db.Column(db.Integer)
    effective_start_date = db.Column(db.Date, nullable=False)
    effective_end_date = db.Column(db.Date, nullable=False)

class RefGeoCbsa(db.Model):
    __tablename__ = 'ref_geo_cbsa'
    __table_args__ = {'schema': MASTER_DB_SCHEMA}
    
    zip_code = db.Column(db.String(5), primary_key=True)
    county_name = db.Column(db.String(100))
    state_code = db.Column(db.String(2))
    cbsa_code = db.Column(db.String(10))
    cbsa_name = db.Column(db.String(100))
    rural_indicator = db.Column(TINYINT(1))

# --- UPDATED CLASS HERE ---
class RefRevCode(db.Model):
    __tablename__ = 'ref_rev_code'
    __table_args__ = {'schema': MASTER_DB_SCHEMA}
    
    rev_code = db.Column(db.String(4), primary_key=True)
    description = db.Column(db.String(255))
    
    # New Columns matching your 'Sophisticated' Schema
    major_category = db.Column(db.String(100)) # Replaces 'category'
    sub_category = db.Column(db.String(100))
    reporting_group = db.Column(db.String(50))
    
    effective_start_date = db.Column(db.Date)
    effective_end_date = db.Column(db.Date)

# ==========================================
# 4. TRANSACTION DOMAIN (Log Tables)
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
    
    log_id = db.Column(db.Integer, primary_key=True)
    claim_id = db.Column(db.String(50))
    line_number = db.Column(db.Integer)
    step_name = db.Column(db.String(100))
    input_value = db.Column(db.String(255))
    operation = db.Column(db.String(50))
    output_value = db.Column(db.String(255))
    message = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)