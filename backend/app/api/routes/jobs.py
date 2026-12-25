import uuid
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.models import ValidationJob, Pipeline, PipelineContract, Finding, ValidationCheck, Report, TransferEvent, InvestigationRun, Evidence, Hypothesis, Recommendation
from app.schemas.jobs import JobCreate, PayloadJobCreate
from app.security.auth import get_db, current_user
from app.services.job_runner import execute_job

router = APIRouter(prefix="/jobs", tags=["jobs"])


def _job_output(job):
    return {
        "job_id": job.id,
        "execution_status": job.execution_status,
        "integrity_status": job.integrity_status,
        "investigation_status": job.investigation_status,
        "current_stage": job.current_stage,
        "attempt": job.attempt,
        "updated_at": job.updated_at.isoformat() if job.updated_at else None,
        "status_url": f"/api/v1/jobs/{job.id}",
    }


@router.post("", status_code=202)
def start_database_job(request: JobCreate, db: Session = Depends(get_db), user=Depends(current_user)):
    pipeline = db.query(Pipeline).filter(Pipeline.id == request.pipeline_id,
                                         Pipeline.workspace_id == user["workspace_id"]).first()
    if not pipeline:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    contract = db.query(PipelineContract).filter(PipelineContract.pipeline_id == pipeline.id).order_by(
        PipelineContract.version.desc()).first()
    job = ValidationJob(
        workspace_id=user["workspace_id"], pipeline_id=pipeline.id,
        contract_id=contract.id if contract else None, transfer_id=request.transfer_id,
        scope=request.scope, contract_snapshot=contract.config if contract else {},
        payload={"expected": {"records": []}, "actual": {"records": []}, "investigate_on_failure": request.investigate_on_failure},
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    report = execute_job(db, job, user["workspace_id"])
    return _job_output(job)


@router.post("/payloads", status_code=202)
def validate_payloads(request: PayloadJobCreate, db: Session = Depends(get_db), user=Depends(current_user)):
    if len(str(request.expected).encode()) + len(str(request.actual).encode()) > 5_242_880:
        raise HTTPException(status_code=413, detail="Payload exceeds the configured size limit")
    contract = dict(request.contract)
    contract["matching_keys"] = request.matching_keys
    job = ValidationJob(
        workspace_id=user["workspace_id"], transfer_id=request.transfer_id or f"TR-{uuid.uuid4().hex[:8]}",
        scope={"batch_id": request.expected.get("batch_id")},
        contract_snapshot=contract,
        payload={"expected": request.expected, "actual": request.actual,
                 "investigate_on_failure": request.investigate_on_failure},
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    execute_job(db, job, user["workspace_id"])
    return _job_output(job)


@router.get("")
def list_jobs(pipeline_id: str | None = None, status: str | None = None,
              db: Session = Depends(get_db), user=Depends(current_user)):
    query = db.query(ValidationJob).filter(ValidationJob.workspace_id == user["workspace_id"])
    if pipeline_id:
        query = query.filter(ValidationJob.pipeline_id == pipeline_id)
    if status:
        query = query.filter(ValidationJob.execution_status == status)
    rows = query.order_by(ValidationJob.created_at.desc()).limit(100).all()
    return {"items": [_job_output(row) for row in rows], "count": len(rows)}


@router.get("/{job_id}")
def get_job(job_id: str, db: Session = Depends(get_db), user=Depends(current_user)):
    job = db.query(ValidationJob).filter(ValidationJob.id == job_id,
                                         ValidationJob.workspace_id == user["workspace_id"]).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    report = db.query(Report).filter(Report.job_id == job.id).order_by(Report.version.desc()).first()
    output = _job_output(job)
    if report:
        output["summary"] = report.report.get("summary")
    return output


@router.get("/{job_id}/checks")
def get_checks(job_id: str, db: Session = Depends(get_db), user=Depends(current_user)):
    job = db.query(ValidationJob).filter(ValidationJob.id == job_id,
                                         ValidationJob.workspace_id == user["workspace_id"]).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    rows = db.query(ValidationCheck).filter(ValidationCheck.job_id == job_id).all()
    return {"items": [{"check_type": r.check_type, "outcome": r.outcome, "counts": r.counts,
                       "coverage": r.coverage, "error_code": r.error_code, "duration_ms": r.duration_ms}
                      for r in rows]}


@router.get("/{job_id}/findings")
def get_findings(job_id: str, page: int = 1, page_size: int = 100,
                 db: Session = Depends(get_db), user=Depends(current_user)):
    job = db.query(ValidationJob).filter(ValidationJob.id == job_id,
                                         ValidationJob.workspace_id == user["workspace_id"]).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    query = db.query(Finding).filter(Finding.job_id == job_id)
    count = query.count()
    rows = query.offset((page - 1) * page_size).limit(page_size).all()
    return {"items": [{"id": r.id, "type": r.issue_type, "record_key": r.record_key,
                       "field": r.field, "severity": r.severity,
                       "redacted_expected": r.redacted_expected, "redacted_actual": r.redacted_actual,
                       "details": r.details} for r in rows],
            "page": page, "page_size": page_size, "count": count}


@router.get("/{job_id}/investigation")
def get_investigation(job_id: str, db: Session = Depends(get_db), user=Depends(current_user)):
    job = db.query(ValidationJob).filter(ValidationJob.id == job_id,
                                         ValidationJob.workspace_id == user["workspace_id"]).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    run = db.query(InvestigationRun).filter(InvestigationRun.job_id == job_id).first()
    if not run:
        return {"status": job.investigation_status, "hypotheses": [], "recommendations": [], "evidence": []}
    evidence = db.query(Evidence).filter(Evidence.investigation_run_id == run.id).all()
    hypotheses = db.query(Hypothesis).filter(Hypothesis.investigation_run_id == run.id).all()
    recommendations = db.query(Recommendation).filter(Recommendation.investigation_run_id == run.id).all()
    return {
        "status": run.status,
        "model_id": run.model_id,
        "evidence": [{"id": r.id, "source_type": r.source_type, "excerpt": r.redacted_excerpt,
                      "reference": r.scoped_reference} for r in evidence],
        "hypotheses": [{"id": r.id, "cause": r.cause, "status": r.status, "strength": r.strength,
                        "explanation": r.explanation, "limitations": r.limitations} for r in hypotheses],
        "recommendations": [{"id": r.id, "action": r.action, "risk": r.risk,
                             "prerequisites": r.prerequisites, "verification": r.verification_plan,
                             "approval_required": bool(r.approval_required)} for r in recommendations],
    }


@router.get("/{job_id}/report")
def get_report(job_id: str, db: Session = Depends(get_db), user=Depends(current_user)):
    job = db.query(ValidationJob).filter(ValidationJob.id == job_id,
                                         ValidationJob.workspace_id == user["workspace_id"]).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    report = db.query(Report).filter(Report.job_id == job_id).order_by(Report.version.desc()).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not ready")
    return report.report


@router.post("/{job_id}/investigation/retry")
def retry_investigation(job_id: str, db: Session = Depends(get_db), user=Depends(current_user)):
    job = db.query(ValidationJob).filter(ValidationJob.id == job_id,
                                         ValidationJob.workspace_id == user["workspace_id"]).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    findings = db.query(Finding).filter(Finding.job_id == job_id).all()
    evidence = [{"status": "OK", "evidence_ids": [], "excerpt": "Retrying existing stored evidence"}]
    finding_dicts = [{"id": f.id, "type": f.issue_type} for f in findings]
    execute_job(db, job, user["workspace_id"])
    return {"status": "QUEUED", "job_id": job_id}


@router.post("/{job_id}/cancel")
def cancel_job(job_id: str, db: Session = Depends(get_db), user=Depends(current_user)):
    job = db.query(ValidationJob).filter(ValidationJob.id == job_id,
                                         ValidationJob.workspace_id == user["workspace_id"]).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.execution_status in ("QUEUED", "RUNNING"):
        job.execution_status = "CANCELLED"
        job.current_stage = "CANCELLED"
        db.commit()
    return _job_output(job)


@router.post("/{job_id}/revalidate")
def revalidate(job_id: str, db: Session = Depends(get_db), user=Depends(current_user)):
    original = db.query(ValidationJob).filter(ValidationJob.id == job_id,
                                              ValidationJob.workspace_id == user["workspace_id"]).first()
    if not original:
        raise HTTPException(status_code=404, detail="Job not found")
    job = ValidationJob(
        workspace_id=user["workspace_id"], pipeline_id=original.pipeline_id,
        contract_id=original.contract_id, transfer_id=original.transfer_id,
        scope=original.scope, original_job_id=original.id,
        contract_snapshot=original.contract_snapshot, payload=original.payload,
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    execute_job(db, job, user["workspace_id"])
    return _job_output(job)
