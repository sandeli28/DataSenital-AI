from sqlalchemy.orm import Session
from app.db.models import TransferLog


def get_transfer_logs(db: Session, workspace_id: str, transfer_id: str, batch_id: str | None = None, limit: int = 100):
    query = db.query(TransferLog).filter(
        TransferLog.workspace_id == workspace_id,
        TransferLog.transfer_id == transfer_id,
    )
    if batch_id:
        query = query.filter(TransferLog.batch_id == batch_id)
    rows = query.limit(limit).all()
    evidence = []
    for index, row in enumerate(rows, 1):
        evidence.append({
            "tool_name": "get_transfer_logs",
            "status": "OK",
            "evidence_ids": [f"EV-{row.id[:8]}"],
            "summary": {"event_code": row.event_code, "level": row.log_level},
            "excerpt": row.redacted_message,
            "sample_truncated": len(rows) == limit,
        })
    if not evidence:
        evidence.append({
            "tool_name": "get_transfer_logs",
            "status": "NOT_FOUND",
            "evidence_ids": [],
            "summary": {"errors": 0, "matched_batch": batch_id},
            "sample_truncated": False,
            "error_code": "NO_LOGS",
        })
    return evidence
