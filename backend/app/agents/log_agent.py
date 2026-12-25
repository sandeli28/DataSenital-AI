from sqlalchemy.orm import Session
from app.tools.evidence_tools import get_transfer_logs


def collect_log_evidence(db: Session, workspace_id: str, transfer_id: str, batch_id: str | None):
    return get_transfer_logs(db, workspace_id, transfer_id, batch_id)
