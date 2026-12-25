from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.models import ValidationJob, Finding
from app.security.auth import get_db, current_user

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/metrics")
def metrics(db: Session = Depends(get_db), user=Depends(current_user)):
    jobs = db.query(ValidationJob).filter(ValidationJob.workspace_id == user["workspace_id"]).all()
    return {
        "completed_jobs": sum(job.execution_status == "COMPLETED" for job in jobs),
        "pass": sum(job.integrity_status == "PASS" for job in jobs),
        "fail": sum(job.integrity_status == "FAIL" for job in jobs),
        "inconclusive": sum(job.integrity_status == "INCONCLUSIVE" for job in jobs),
        "unresolved_findings": sum(
            db.query(Finding).filter(Finding.job_id == job.id).count()
            for job in jobs if job.integrity_status == "FAIL"
        ),
    }
