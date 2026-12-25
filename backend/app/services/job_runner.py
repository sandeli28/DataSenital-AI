from datetime import datetime, timezone
from sqlalchemy.orm import Session

from app.db.models import ValidationJob, ValidationCheck, Finding, InvestigationRun, Evidence, Hypothesis, Recommendation, Report, TransferLog
from app.agents.log_agent import collect_log_evidence
from app.agents.validation_agent import run_validation
from app.workflows.graph import run_investigation
from app.workflows.verification import verify_report


def execute_job(db: Session, job: ValidationJob, workspace_id: str) -> dict:
    job.execution_status = "RUNNING"
    job.current_stage = "VALIDATING"
    job.updated_at = datetime.now(timezone.utc)
    db.commit()

    try:
        payload = job.payload or {}
        contract = job.contract_snapshot or {}
        result = run_validation(payload.get("expected", {}), payload.get("actual", {}), contract)
    except Exception as exc:
        job.execution_status = "FAILED"
        job.integrity_status = "INCONCLUSIVE"
        job.investigation_status = "UNAVAILABLE"
        job.current_stage = "VALIDATION_ERROR"
        error_report = {
            "schema_version": "1.0",
            "job_id": job.id,
            "transfer_id": job.transfer_id,
            "execution_status": "FAILED",
            "integrity_status": "INCONCLUSIVE",
            "investigation_status": "UNAVAILABLE",
            "summary": {"source_rows": None, "destination_rows": None, "affected_unique_records": 0},
            "checks": [],
            "findings": [],
            "coverage": {"finding_count": 0, "check_count": 0},
            "caveats": [f"Deterministic validation did not complete: {type(exc).__name__}"],
        }
        db.add(Report(job_id=job.id, version=1, report=error_report))
        db.commit()
        return {"error": type(exc).__name__}

    for check in result["checks"]:
        db.add(ValidationCheck(
            job_id=job.id,
            check_type=check["check_type"],
            outcome=check["outcome"],
            counts=check["counts"],
            coverage=check["coverage"],
            error_code=check["error_code"],
            duration_ms=check["duration_ms"],
        ))
    db.flush()

    for finding in result["findings"]:
        db.add(Finding(
            job_id=job.id,
            issue_type=finding["type"],
            record_key=finding.get("record_key"),
            field=finding.get("field"),
            severity=finding.get("severity", "HIGH"),
            redacted_expected=finding.get("redacted_expected"),
            redacted_actual=finding.get("redacted_actual"),
            details=finding.get("details"),
        ))

    job.integrity_status = result["integrity_status"]
    job.execution_status = "COMPLETED"
    job.current_stage = "REPORTING"

    investigation_run = None
    if result["integrity_status"] == "FAIL" and (job.payload or {}).get("investigate_on_failure", True):
        job.investigation_status = "RUNNING"
        db.commit()
        investigation_run = InvestigationRun(
            job_id=job.id,
            status="RUNNING",
            model_id=__import__("app.config", fromlist=["get_settings"]).get_settings().groq_model,
            model_params={"temperature": 0},
            prompt_version="rca-v1",
            token_usage={},
        )
        db.add(investigation_run)
        db.flush()

        evidence_items = [
            item for item in collect_log_evidence(db, workspace_id, job.transfer_id or "", job.scope.get("batch_id"))
            if item.get("status") == "OK"
        ]
        evidence_ids = []
        for index, item in enumerate(evidence_items, 1):
            if item["status"] == "NOT_FOUND":
                continue
            evidence_ids.append(f"EV-{investigation_run.id[:8]}-{index}")
            item["evidence_ids"] = [evidence_ids[-1]]
            db.add(Evidence(
                id=evidence_ids[-1],
                investigation_run_id=investigation_run.id,
                source_type="transfer_log",
                scoped_reference=f"{job.transfer_id}/{job.scope}",
                redacted_excerpt=item.get("excerpt"),
            ))

        investigation = run_investigation(result["findings"], evidence_items)
        investigation_status = investigation["status"]
        if investigation_status == "UNAVAILABLE":
            job.investigation_status = "UNAVAILABLE"
            investigation_run.status = "UNAVAILABLE"
        elif investigation_status == "UNDETERMINED":
            job.investigation_status = "UNDETERMINED"
            investigation_run.status = "COMPLETED"
        else:
            job.investigation_status = "COMPLETED"
            investigation_run.status = "COMPLETED"

        valid, verification_errors = verify_report(result["findings"], evidence_ids, investigation["hypotheses"])
        if not valid:
            investigation_run.status = "FAILED"
            job.investigation_status = "FAILED"

        for item in investigation["hypotheses"]:
            db.add(Hypothesis(
                investigation_run_id=investigation_run.id,
                cause=item["cause"],
                status=item["status"],
                strength=item["evidence_strength"],
                explanation=item["explanation"],
                limitations=item["limitations"],
            ))
        db.flush()
        for item in investigation["recommendations"]:
            db.add(Recommendation(
                investigation_run_id=investigation_run.id,
                action=item["action"],
                risk=item["risk"],
                prerequisites=[],
                verification_plan={"steps": [item["verification"]]},
                approval_required=1 if item["requires_approval"] else 0,
            ))
    elif result["integrity_status"] == "PASS":
        job.investigation_status = "NOT_REQUIRED"

    report = dict(result)
    report["job_id"] = job.id
    report["transfer_id"] = job.transfer_id
    report["execution_status"] = "COMPLETED"
    report["investigation_status"] = job.investigation_status
    report["generated_at"] = datetime.now(timezone.utc).isoformat()
    report["coverage"] = {
        "finding_count": len(result["findings"]),
        "check_count": len(result["checks"]),
    }
    report["caveats"] = ["Synthetic or supplied payload evidence is bounded to the configured scope."]
    db.add(Report(job_id=job.id, investigation_run_id=investigation_run.id if investigation_run else None,
                  version=1, report=report))
    job.current_stage = "COMPLETED"
    job.updated_at = datetime.now(timezone.utc)
    db.commit()
    return report
