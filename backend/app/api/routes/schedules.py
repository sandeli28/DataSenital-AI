from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.models import Pipeline, Schedule
from app.security.auth import get_db, current_user

router = APIRouter(prefix="/schedules", tags=["schedules"])


@router.post("", status_code=201)
def create_schedule(request: dict, db: Session = Depends(get_db), user=Depends(current_user)):
    pipeline_id = request.get("pipeline_id")
    interval = int(request.get("interval_seconds", 3600))
    if interval < 60:
        raise HTTPException(status_code=400, detail="Minimum interval is 60 seconds")
    pipeline = db.query(Pipeline).filter(Pipeline.id == pipeline_id,
                                         Pipeline.workspace_id == user["workspace_id"]).first()
    if not pipeline:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    row = Schedule(pipeline_id=pipeline_id, interval_seconds=interval, enabled=1)
    db.add(row)
    db.commit()
    return {"id": row.id, "pipeline_id": pipeline_id, "interval_seconds": interval, "enabled": True}
