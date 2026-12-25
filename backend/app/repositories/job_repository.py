from sqlalchemy.orm import Session
from app.db.models import ValidationJob, ValidationCheck, Finding, Report


def save_job(db: Session, job: ValidationJob):
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def get_job(db: Session, job_id: str, workspace_id: str):
    return db.query(ValidationJob).filter(
        ValidationJob.id == job_id,
        ValidationJob.workspace_id == workspace_id,
    ).first()
