from celery import Celery
from app.config import get_settings

settings = get_settings()
celery_app = Celery("datasentinel", broker=settings.redis_url, backend=settings.redis_url)
celery_app.conf.task_track_started = True
celery_app.conf.task_acks_late = True
celery_app.conf.worker_cancel_long_running_tasks_on_connection_loss = True


@celery_app.task(bind=True, max_retries=3)
def execute_queued_job(self, job_id: str, workspace_id: str):
    from app.db.session import SessionLocal
    from app.db.models import ValidationJob
    from app.services.job_runner import execute_job
    db = SessionLocal()
    try:
        job = db.query(ValidationJob).filter(ValidationJob.id == job_id,
                                             ValidationJob.workspace_id == workspace_id).first()
        if not job:
            return {"status": "NOT_FOUND"}
        return execute_job(db, job, workspace_id)
    finally:
        db.close()


if __name__ == "__main__":
    celery_app.worker_main(["worker", "--loglevel=INFO"])
