from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.models import Pipeline, TransferEvent, TransferLog, ValidationJob
from app.schemas.jobs import EventCreate
from app.security.auth import get_db, current_user
from app.services.job_runner import execute_job

router = APIRouter(prefix="/events", tags=["events"])


@router.post("/transfer-completed", status_code=202)
def transfer_completed(event: EventCreate, db: Session = Depends(get_db), user=Depends(current_user)):
    pipeline = db.query(Pipeline).filter(Pipeline.id == event.pipeline_id,
                                         Pipeline.workspace_id == user["workspace_id"]).first()
    if not pipeline:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    existing = db.query(TransferEvent).filter(
        TransferEvent.pipeline_id == event.pipeline_id,
        TransferEvent.external_event_id == event.event_id,
    ).first()
    if existing:
        return {"status": "DEDUPLICATED", "event_id": existing.id}
    transfer_event = TransferEvent(
        pipeline_id=event.pipeline_id, external_event_id=event.event_id,
        transfer_id=event.transfer_id, batch_id=event.batch_id,
        event_metadata=event.model_dump(),
    )
    db.add(transfer_event)
    db.flush()
    job = ValidationJob(
        workspace_id=user["workspace_id"], pipeline_id=pipeline.id,
        transfer_id=event.transfer_id, scope={"batch_id": event.batch_id},
        payload={"expected": {"records": []}, "actual": {"records": []}, "investigate_on_failure": True},
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    execute_job(db, job, user["workspace_id"])
    return {"status": "QUEUED", "job_id": job.id, "event_id": transfer_event.id}


@router.post("/logs", status_code=202)
def ingest_logs(log: dict, db: Session = Depends(get_db), user=Depends(current_user)):
    required = {"pipeline_id", "transfer_id", "event_code", "message"}
    if not required.issubset(log):
        raise HTTPException(status_code=400, detail="Missing required log fields")
    row = TransferLog(
        workspace_id=user["workspace_id"], pipeline_id=log["pipeline_id"],
        transfer_id=log["transfer_id"], batch_id=log.get("batch_id"),
        log_level=log.get("level", "INFO"), event_code=log["event_code"],
        redacted_message=log["message"][:2000],
        attributes={"safe": True},
    )
    db.add(row)
    db.commit()
    return {"status": "ACCEPTED", "log_id": row.id}
