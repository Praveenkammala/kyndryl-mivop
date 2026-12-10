import uuid
from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import relationship
from app.core.database import Base


def _uuid() -> str:
    return str(uuid.uuid4())


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Tenant(Base):
    __tablename__ = "tenants"

    id = Column(String(36), primary_key=True, default=_uuid)
    name = Column(String(150), nullable=False, unique=True)
    slug = Column(String(80), nullable=False, unique=True, index=True)
    industry = Column(String(100), nullable=False, default="Financial Services")
    is_simulated = Column(Boolean, default=True, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)

    users = relationship("User", back_populates="tenant", cascade="all, delete-orphan")
    environments = relationship("Environment", back_populates="tenant", cascade="all, delete-orphan")
    applications = relationship("Application", back_populates="tenant", cascade="all, delete-orphan")


class User(Base):
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=_uuid)
    tenant_id = Column(String(36), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    email = Column(String(255), nullable=False, unique=True, index=True)
    full_name = Column(String(150), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(64), nullable=False, default="l1_l2_operator")
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    last_login_at = Column(DateTime(timezone=True), nullable=True)

    tenant = relationship("Tenant", back_populates="users")


class Environment(Base):
    __tablename__ = "environments"

    id = Column(String(36), primary_key=True, default=_uuid)
    tenant_id = Column(String(36), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(80), nullable=False)  # e.g., PROD-LPAR1, UAT-LPAR2, DR-LPAR1
    env_type = Column(String(32), nullable=False, default="PROD")  # PROD, UAT, DR, DEV
    zos_version = Column(String(32), nullable=False, default="z/OS 2.5")
    hardware_model = Column(String(64), nullable=False, default="IBM z16")
    total_msu = Column(Float, nullable=False, default=1500.0)
    is_simulated = Column(Boolean, default=True, nullable=False)

    tenant = relationship("Tenant", back_populates="environments")


class Application(Base):
    __tablename__ = "applications"

    id = Column(String(36), primary_key=True, default=_uuid)
    tenant_id = Column(String(36), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    environment_id = Column(String(36), ForeignKey("environments.id", ondelete="SET NULL"), nullable=True)
    app_code = Column(String(40), nullable=False, index=True)
    name = Column(String(150), nullable=False)
    criticality = Column(String(32), nullable=False, default="Tier-1")  # Tier-1, Tier-2, Tier-3
    primary_language = Column(String(64), nullable=False, default="COBOL")
    database_tech = Column(String(64), nullable=False, default="DB2")
    transaction_manager = Column(String(64), nullable=False, default="CICS")
    integration_coupling = Column(String(32), nullable=False, default="Tight")  # Tight, Moderate, Loose
    availability_req_pct = Column(Float, nullable=False, default=99.95)
    latency_sensitivity = Column(String(32), nullable=False, default="High")  # High, Medium, Low
    annual_msu_share_pct = Column(Float, nullable=False, default=15.0)
    is_simulated = Column(Boolean, default=True, nullable=False)

    tenant = relationship("Tenant", back_populates="applications")


class Incident(Base):
    __tablename__ = "incidents"
    __table_args__ = (Index("ix_incidents_tenant_created", "tenant_id", "created_at"),)

    id = Column(String(36), primary_key=True, default=_uuid)
    tenant_id = Column(String(36), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    environment_id = Column(String(36), ForeignKey("environments.id", ondelete="SET NULL"), nullable=True)
    application_id = Column(String(36), ForeignKey("applications.id", ondelete="SET NULL"), nullable=True)
    incident_key = Column(String(64), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    category = Column(String(80), nullable=False, default="Batch Failure")
    severity = Column(String(16), nullable=False, default="High")  # Critical, High, Medium, Low
    subsystem = Column(String(32), nullable=False, default="JES2")  # JES2, CICS, DB2, IMS, RACF, VSAM, DASD
    status = Column(String(32), nullable=False, default="Open")  # Open, Investigating, Resolved
    manual_effort_minutes = Column(Float, nullable=False, default=45.0)
    resolution_notes = Column(Text, nullable=True)
    cluster_id = Column(String(64), nullable=True, index=True)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    resolved_at = Column(DateTime(timezone=True), nullable=True)
    is_simulated = Column(Boolean, default=True, nullable=False)


class BatchJob(Base):
    __tablename__ = "batch_jobs"

    id = Column(String(36), primary_key=True, default=_uuid)
    tenant_id = Column(String(36), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    environment_id = Column(String(36), ForeignKey("environments.id", ondelete="SET NULL"), nullable=True)
    application_id = Column(String(36), ForeignKey("applications.id", ondelete="SET NULL"), nullable=True)
    job_name = Column(String(64), nullable=False, index=True)
    subsystem = Column(String(32), nullable=False, default="JES2")
    schedule_window_start = Column(String(16), nullable=False, default="22:00")
    schedule_window_end = Column(String(16), nullable=False, default="04:00")
    expected_duration_sec = Column(Integer, nullable=False, default=1800)
    sla_tier = Column(String(32), nullable=False, default="Gold")
    dependencies_json = Column(JSON, default=list)
    is_simulated = Column(Boolean, default=True, nullable=False)


class JobExecution(Base):
    __tablename__ = "job_executions"
    __table_args__ = (Index("ix_job_exec_tenant_date", "tenant_id", "run_date"),)

    id = Column(String(36), primary_key=True, default=_uuid)
    tenant_id = Column(String(36), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    batch_job_id = Column(String(36), ForeignKey("batch_jobs.id", ondelete="CASCADE"), nullable=False, index=True)
    run_date = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    duration_sec = Column(Integer, nullable=False)
    return_code = Column(String(16), nullable=False, default="0000")
    abend_code = Column(String(16), nullable=True)
    cpu_sec = Column(Float, nullable=False, default=12.5)
    status = Column(String(32), nullable=False, default="Completed")  # Completed, Failed, Delayed
    delayed_minutes = Column(Float, nullable=False, default=0.0)
    is_simulated = Column(Boolean, default=True, nullable=False)


class InfrastructureMetric(Base):
    __tablename__ = "infrastructure_metrics"
    __table_args__ = (Index("ix_infra_tenant_ts", "tenant_id", "metric_timestamp"),)

    id = Column(String(36), primary_key=True, default=_uuid)
    tenant_id = Column(String(36), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    environment_id = Column(String(36), ForeignKey("environments.id", ondelete="SET NULL"), nullable=True)
    subsystem = Column(String(32), nullable=False, default="z/OS")
    metric_timestamp = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    cpu_util_pct = Column(Float, nullable=False)
    memory_util_pct = Column(Float, nullable=False)
    dasd_util_pct = Column(Float, nullable=False)
    msu_used = Column(Float, nullable=False)
    msu_capacity = Column(Float, nullable=False)
    iops = Column(Float, nullable=False, default=4500.0)
    is_simulated = Column(Boolean, default=True, nullable=False)


class CapacityRecord(Base):
    __tablename__ = "capacity_records"

    id = Column(String(36), primary_key=True, default=_uuid)
    tenant_id = Column(String(36), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    environment_id = Column(String(36), ForeignKey("environments.id", ondelete="SET NULL"), nullable=True)
    period_date = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    msu_peak = Column(Float, nullable=False)
    msu_avg = Column(Float, nullable=False)
    storage_tb_used = Column(Float, nullable=False)
    storage_tb_total = Column(Float, nullable=False)
    growth_rate_pct = Column(Float, nullable=False, default=0.0)
    is_simulated = Column(Boolean, default=True, nullable=False)


class SLARecord(Base):
    __tablename__ = "sla_records"

    id = Column(String(36), primary_key=True, default=_uuid)
    tenant_id = Column(String(36), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    environment_id = Column(String(36), ForeignKey("environments.id", ondelete="SET NULL"), nullable=True)
    application_id = Column(String(36), ForeignKey("applications.id", ondelete="SET NULL"), nullable=True)
    period_date = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    target_pct = Column(Float, nullable=False, default=99.9)
    actual_pct = Column(Float, nullable=False)
    breaches_count = Column(Integer, nullable=False, default=0)
    is_simulated = Column(Boolean, default=True, nullable=False)


class OperationalActivity(Base):
    __tablename__ = "operational_activities"

    id = Column(String(36), primary_key=True, default=_uuid)
    tenant_id = Column(String(36), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    application_id = Column(String(36), ForeignKey("applications.id", ondelete="SET NULL"), nullable=True)
    activity_type = Column(String(100), nullable=False)
    description = Column(Text, nullable=False)
    frequency_per_month = Column(Integer, nullable=False, default=10)
    manual_minutes = Column(Float, nullable=False, default=30.0)
    automatable = Column(Boolean, default=True, nullable=False)
    is_simulated = Column(Boolean, default=True, nullable=False)


class CostAssumption(Base):
    __tablename__ = "cost_assumptions"

    id = Column(String(36), primary_key=True, default=_uuid)
    tenant_id = Column(String(36), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, unique=True)
    labor_rate_hourly = Column(Float, nullable=True)  # None => Insufficient data to calculate
    msu_monthly_cost = Column(Float, nullable=True)
    dasd_tb_monthly_cost = Column(Float, nullable=True)
    downtime_hourly_cost = Column(Float, nullable=True)
    currency = Column(String(8), nullable=False, default="USD")
    is_simulated = Column(Boolean, default=True, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)


class AnalysisRun(Base):
    __tablename__ = "analysis_runs"

    id = Column(String(36), primary_key=True, default=_uuid)
    tenant_id = Column(String(36), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    run_type = Column(String(64), nullable=False, default="full_intelligence")
    status = Column(String(32), nullable=False, default="completed")
    ai_provider = Column(String(64), nullable=False, default="demo")
    started_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    completed_at = Column(DateTime(timezone=True), default=_utcnow, nullable=True)
    duration_ms = Column(Integer, nullable=False, default=0)
    summary_json = Column(JSON, default=dict)


class Finding(Base):
    __tablename__ = "findings"

    id = Column(String(36), primary_key=True, default=_uuid)
    tenant_id = Column(String(36), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    analysis_run_id = Column(String(36), ForeignKey("analysis_runs.id", ondelete="SET NULL"), nullable=True)
    module = Column(String(64), nullable=False, index=True)  # operational, batch, incident, capacity
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    evidence_json = Column(JSON, default=list)
    affected_system = Column(String(150), nullable=False)
    probable_root_cause = Column(Text, nullable=False)
    operational_impact = Column(Text, nullable=False)
    business_impact = Column(Text, nullable=False)
    confidence_score = Column(Float, nullable=False, default=0.82)
    confidence_level = Column(String(32), nullable=False, default="High")  # High, Medium, Low
    recommended_action = Column(Text, nullable=False)
    required_human_validation = Column(Text, nullable=False)
    fact_type = Column(String(64), nullable=False, default="Analytical Inference")  # Verified Fact, Analytical Inference, AI Hypothesis
    review_status = Column(String(32), nullable=False, default="Pending Review")  # Pending Review, Approved, Rejected
    reviewed_by = Column(String(150), nullable=True)
    reviewed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    is_simulated = Column(Boolean, default=True, nullable=False)


class Recommendation(Base):
    __tablename__ = "recommendations"

    id = Column(String(36), primary_key=True, default=_uuid)
    tenant_id = Column(String(36), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    finding_id = Column(String(36), ForeignKey("findings.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    action_type = Column(String(64), nullable=False, default="Automation")
    priority_tier = Column(String(32), nullable=False, default="High")  # Critical, High, Medium, Low
    priority_score = Column(Float, nullable=False, default=75.0)
    business_impact_score = Column(Float, nullable=False, default=80.0)
    operational_impact_score = Column(Float, nullable=False, default=75.0)
    cost_savings_score = Column(Float, nullable=False, default=70.0)
    risk_reduction_score = Column(Float, nullable=False, default=80.0)
    effort_score = Column(Float, nullable=False, default=40.0)  # lower is easier
    feasibility_score = Column(Float, nullable=False, default=85.0)
    time_to_benefit_weeks = Column(Integer, nullable=False, default=6)
    status = Column(String(32), nullable=False, default="Proposed")  # Proposed, Accepted, Deferred


class BusinessValueEstimate(Base):
    __tablename__ = "business_value_estimates"

    id = Column(String(36), primary_key=True, default=_uuid)
    tenant_id = Column(String(36), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    finding_id = Column(String(36), ForeignKey("findings.id", ondelete="CASCADE"), nullable=True)
    title = Column(String(255), nullable=False)
    baseline_description = Column(Text, nullable=False)
    affected_workloads = Column(String(255), nullable=False)
    manual_hours_saved_monthly = Column(Float, nullable=False, default=0.0)
    msu_saved_monthly = Column(Float, nullable=False, default=0.0)
    annual_labor_savings = Column(Float, nullable=True)
    annual_infra_savings = Column(Float, nullable=True)
    total_annual_value = Column(Float, nullable=True)
    calculation_methodology = Column(Text, nullable=False)
    value_classification = Column(String(32), nullable=False, default="Modelled Estimate")  # Measured Savings, Modelled Estimate, Hypothetical Opportunity
    insufficient_data = Column(Boolean, default=False, nullable=False)
    missing_inputs_json = Column(JSON, default=list)
    complexity = Column(String(32), nullable=False, default="Medium")
    time_to_realize_months = Column(Integer, nullable=False, default=3)
    is_simulated = Column(Boolean, default=True, nullable=False)


class ModernizationAssessment(Base):
    __tablename__ = "modernization_assessments"

    id = Column(String(36), primary_key=True, default=_uuid)
    tenant_id = Column(String(36), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    application_id = Column(String(36), ForeignKey("applications.id", ondelete="CASCADE"), nullable=False, index=True)
    strategy = Column(String(80), nullable=False)
    strategy_rationale = Column(Text, nullable=False)
    technical_constraints_json = Column(JSON, default=list)
    risks_json = Column(JSON, default=list)
    missing_info_json = Column(JSON, default=list)
    business_value_score = Column(Float, nullable=False)
    complexity_score = Column(Float, nullable=False)
    confidence_level = Column(String(32), nullable=False, default="High")
    assessed_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    is_simulated = Column(Boolean, default=True, nullable=False)


class KnowledgeDocument(Base):
    __tablename__ = "knowledge_documents"

    id = Column(String(36), primary_key=True, default=_uuid)
    tenant_id = Column(String(36), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    filename = Column(String(255), nullable=False)
    doc_type = Column(String(32), nullable=False)
    domain_tag = Column(String(64), nullable=False, default="z/OS")
    char_count = Column(Integer, nullable=False, default=0)
    chunk_count = Column(Integer, nullable=False, default=0)
    uploaded_by = Column(String(150), nullable=False)
    uploaded_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    is_simulated = Column(Boolean, default=True, nullable=False)


class DocumentChunk(Base):
    __tablename__ = "document_chunks"

    id = Column(String(36), primary_key=True, default=_uuid)
    document_id = Column(String(36), ForeignKey("knowledge_documents.id", ondelete="CASCADE"), nullable=False, index=True)
    tenant_id = Column(String(36), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    chunk_index = Column(Integer, nullable=False)
    content = Column(Text, nullable=False)
    metadata_json = Column(JSON, default=dict)


class DataImportJob(Base):
    __tablename__ = "data_import_jobs"

    id = Column(String(36), primary_key=True, default=_uuid)
    tenant_id = Column(String(36), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    filename = Column(String(255), nullable=False)
    dataset_type = Column(String(64), nullable=False)
    file_format = Column(String(16), nullable=False)
    total_rows = Column(Integer, nullable=False, default=0)
    valid_rows = Column(Integer, nullable=False, default=0)
    duplicate_rows = Column(Integer, nullable=False, default=0)
    error_rows = Column(Integer, nullable=False, default=0)
    quality_score = Column(Float, nullable=False, default=100.0)
    lineage_json = Column(JSON, default=dict)
    errors_json = Column(JSON, default=list)
    uploaded_by = Column(String(150), nullable=False)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    is_simulated = Column(Boolean, default=True, nullable=False)


class AuditEvent(Base):
    __tablename__ = "audit_events"

    id = Column(String(36), primary_key=True, default=_uuid)
    tenant_id = Column(String(36), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(String(36), nullable=True)
    user_email = Column(String(255), nullable=True)
    action = Column(String(100), nullable=False)
    resource_type = Column(String(80), nullable=False)
    resource_id = Column(String(80), nullable=True)
    details_json = Column(JSON, default=dict)
    ip_address = Column(String(64), nullable=True)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)


class ImpactMetric(Base):
    __tablename__ = "impact_metrics"

    id = Column(String(36), primary_key=True, default=_uuid)
    tenant_id = Column(String(36), ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    scenario_name = Column(String(150), nullable=False)
    baseline_analysis_min = Column(Float, nullable=False)
    assisted_analysis_min = Column(Float, nullable=False)
    baseline_report_min = Column(Float, nullable=False)
    assisted_report_min = Column(Float, nullable=False)
    recurring_incidents_detected = Column(Integer, nullable=False, default=0)
    batch_patterns_detected = Column(Integer, nullable=False, default=0)
    recommendations_accepted = Column(Integer, nullable=False, default=0)
    measured_hours_saved = Column(Float, nullable=False, default=0.0)
    estimated_cost_savings = Column(Float, nullable=False, default=0.0)
    measurement_type = Column(String(64), nullable=False, default="Controlled Test Scenario (Simulated)")
    recorded_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
