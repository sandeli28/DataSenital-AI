import uuid
from datetime import datetime, timezone
from sqlalchemy import JSON, Column, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship
from app.db.session import Base


def utcnow():
    return datetime.now(timezone.utc)


def uid():
    return str(uuid.uuid4())


class Workspace(Base):
    __tablename__ = "workspaces"
    id = Column(String, primary_key=True, default=uid)
    name = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)


class User(Base):
    __tablename__ = "users"
    id = Column(String, primary_key=True, default=uid)
    workspace_id = Column(String, ForeignKey("workspaces.id"), nullable=False)
    email = Column(String, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String, nullable=False, default="developer")
    is_active = Column(Integer, nullable=False, default=1)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    __table_args__ = (UniqueConstraint("workspace_id", "email"),)


class Connection(Base):
    __tablename__ = "connections"
    id = Column(String, primary_key=True, default=uid)
    workspace_id = Column(String, nullable=False)
    name = Column(String, nullable=False)
    kind = Column(String, nullable=False)
    host = Column(String)
    port = Column(Integer)
    db_name = Column(String)
    username = Column(String)
    encrypted_secret = Column(Text)
    status = Column(String, default="NOT_TESTED")


class Pipeline(Base):
    __tablename__ = "pipelines"
    id = Column(String, primary_key=True, default=uid)
    workspace_id = Column(String, nullable=False)
    source_connection_id = Column(String)
    destination_connection_id = Column(String)
    name = Column(String, nullable=False)
    enabled = Column(Integer, default=1)


class PipelineContract(Base):
    __tablename__ = "pipeline_contracts"
    id = Column(String, primary_key=True, default=uid)
    pipeline_id = Column(String, ForeignKey("pipelines.id"), nullable=False)
    version = Column(Integer, nullable=False)
    config = Column(JSON, nullable=False)
    created_by = Column(String)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    __table_args__ = (UniqueConstraint("pipeline_id", "version"),)


class TransferEvent(Base):
    __tablename__ = "transfer_events"
    id = Column(String, primary_key=True, default=uid)
    pipeline_id = Column(String, nullable=False)
    external_event_id = Column(String, nullable=False)
    transfer_id = Column(String, nullable=False)
    batch_id = Column(String)
    event_metadata = Column(JSON)
    received_at = Column(DateTime(timezone=True), default=utcnow)
    __table_args__ = (UniqueConstraint("pipeline_id", "external_event_id"),)


class ValidationJob(Base):
    __tablename__ = "validation_jobs"
    id = Column(String, primary_key=True, default=uid)
    workspace_id = Column(String, nullable=False)
    pipeline_id = Column(String, nullable=True)
    contract_id = Column(String, nullable=True)
    transfer_id = Column(String)
    scope = Column(JSON, default=dict)
    original_job_id = Column(String, nullable=True)
    execution_status = Column(String, default="QUEUED")
    integrity_status = Column(String, default="NOT_EVALUATED")
    investigation_status = Column(String, default="NOT_STARTED")
    current_stage = Column(String, default="QUEUED")
    attempt = Column(Integer, default=1)
    payload = Column(JSON)
    contract_snapshot = Column(JSON)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class ValidationCheck(Base):
    __tablename__ = "validation_checks"
    id = Column(String, primary_key=True, default=uid)
    job_id = Column(String, ForeignKey("validation_jobs.id"), nullable=False)
    check_type = Column(String, nullable=False)
    outcome = Column(String, nullable=False)
    counts = Column(JSON)
    coverage = Column(JSON)
    error_code = Column(String)
    duration_ms = Column(Integer)


class Finding(Base):
    __tablename__ = "findings"
    id = Column(String, primary_key=True, default=uid)
    job_id = Column(String, ForeignKey("validation_jobs.id"), nullable=False)
    check_id = Column(String)
    issue_type = Column(String, nullable=False)
    record_key = Column(JSON)
    field = Column(String)
    severity = Column(String, default="HIGH")
    redacted_expected = Column(JSON)
    redacted_actual = Column(JSON)
    details = Column(JSON)


class TransferLog(Base):
    __tablename__ = "transfer_logs"
    id = Column(String, primary_key=True, default=uid)
    workspace_id = Column(String, nullable=False)
    pipeline_id = Column(String)
    transfer_id = Column(String)
    batch_id = Column(String)
    log_level = Column(String)
    event_code = Column(String)
    timestamp = Column(DateTime(timezone=True), default=utcnow)
    redacted_message = Column(Text)
    attributes = Column(JSON)


class InvestigationRun(Base):
    __tablename__ = "investigation_runs"
    id = Column(String, primary_key=True, default=uid)
    job_id = Column(String, ForeignKey("validation_jobs.id"), nullable=False)
    status = Column(String, default="NOT_STARTED")
    model_id = Column(String)
    model_params = Column(JSON)
    prompt_version = Column(String)
    token_usage = Column(JSON)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class Evidence(Base):
    __tablename__ = "evidence"
    id = Column(String, primary_key=True, default=uid)
    investigation_run_id = Column(String, ForeignKey("investigation_runs.id"), nullable=False)
    finding_id = Column(String, nullable=True)
    source_type = Column(String)
    scoped_reference = Column(String)
    redacted_excerpt = Column(Text)
    timestamp = Column(DateTime(timezone=True), default=utcnow)


class Hypothesis(Base):
    __tablename__ = "hypotheses"
    id = Column(String, primary_key=True, default=uid)
    investigation_run_id = Column(String, ForeignKey("investigation_runs.id"), nullable=False)
    cause = Column(String)
    status = Column(String)
    strength = Column(String)
    explanation = Column(Text)
    limitations = Column(JSON)


class HypothesisEvidence(Base):
    __tablename__ = "hypothesis_evidence"
    hypothesis_id = Column(String, ForeignKey("hypotheses.id"), primary_key=True)
    evidence_id = Column(String, ForeignKey("evidence.id"), primary_key=True)


class HypothesisFinding(Base):
    __tablename__ = "hypothesis_findings"
    hypothesis_id = Column(String, ForeignKey("hypotheses.id"), primary_key=True)
    finding_id = Column(String, ForeignKey("findings.id"), primary_key=True)


class Recommendation(Base):
    __tablename__ = "recommendations"
    id = Column(String, primary_key=True, default=uid)
    investigation_run_id = Column(String, ForeignKey("investigation_runs.id"), nullable=False)
    hypothesis_id = Column(String)
    action = Column(Text)
    risk = Column(Text)
    prerequisites = Column(JSON)
    verification_plan = Column(JSON)
    approval_required = Column(Integer, default=1)


class Review(Base):
    __tablename__ = "reviews"
    id = Column(String, primary_key=True, default=uid)
    recommendation_id = Column(String, nullable=False)
    reviewer_id = Column(String)
    decision = Column(String)
    reason = Column(Text)
    created_at = Column(DateTime(timezone=True), default=utcnow)


class AgentRun(Base):
    __tablename__ = "agent_runs"
    id = Column(String, primary_key=True, default=uid)
    investigation_run_id = Column(String, ForeignKey("investigation_runs.id"), nullable=False)
    node = Column(String)
    status = Column(String)
    tool_names = Column(JSON)
    duration_ms = Column(Integer)
    error_code = Column(String)


class Report(Base):
    __tablename__ = "reports"
    id = Column(String, primary_key=True, default=uid)
    job_id = Column(String, ForeignKey("validation_jobs.id"), nullable=False)
    investigation_run_id = Column(String, nullable=True)
    version = Column(Integer, default=1)
    report = Column(JSON)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    __table_args__ = (UniqueConstraint("job_id", "version"),)


class AuditEvent(Base):
    __tablename__ = "audit_events"
    id = Column(String, primary_key=True, default=uid)
    workspace_id = Column(String, nullable=False)
    actor_id = Column(String)
    action = Column(String)
    resource_type = Column(String)
    resource_id = Column(String)
    safe_metadata = Column(JSON)
    created_at = Column(DateTime(timezone=True), default=utcnow)


class SimulatorRun(Base):
    __tablename__ = "simulator_runs"
    id = Column(String, primary_key=True, default=uid)
    job_id = Column(String, nullable=True)
    seed = Column(Integer)
    scenario_config = Column(JSON)
    ground_truth_ref = Column(Text)
    status = Column(String)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class Schedule(Base):
    __tablename__ = "schedules"
    id = Column(String, primary_key=True, default=uid)
    pipeline_id = Column(String, nullable=False)
    interval_seconds = Column(Integer)
    enabled = Column(Integer, default=1)
    next_run_at = Column(DateTime(timezone=True))
