from typing import TypedDict, Any


class InvestigationState(TypedDict, total=False):
    job_id: str
    pipeline_id: str
    transfer_id: str
    contract_version: str
    source_snapshot_ref: str
    destination_snapshot_ref: str
    required_checks: list[str]
    check_results: list[dict[str, Any]]
    finding_ids: list[str]
    evidence_ids: list[str]
    hypotheses: list[dict[str, Any]]
    recommendations: list[dict[str, Any]]
    pending_evidence_requests: list[dict[str, Any]]
    tool_calls_used: int
    investigation_attempts: int
    token_usage: dict[str, int]
    investigation_status: str
    final_report_id: str
