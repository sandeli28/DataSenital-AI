from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from simulator.generators import generate_payload_pair
from app.db.models import SimulatorRun, ValidationJob
from app.security.auth import get_db, current_user
from app.services.job_runner import execute_job

router = APIRouter(prefix="/simulator", tags=["simulator"])


@router.post("/runs", status_code=202)
def run_scenario(config: dict, db: Session = Depends(get_db), user=Depends(current_user)):
    seed = int(config.get("seed", 1001))
    scenario = config.get("scenario", "S1")
    record_count = int(config.get("record_count", 100))
    pair = generate_payload_pair(seed, scenario, record_count)
    run = SimulatorRun(seed=seed, scenario_config=config, ground_truth_ref=f"hidden:{scenario}",
                       status="COMPLETED")
    db.add(run)
    db.flush()
    job = ValidationJob(
        workspace_id=user["workspace_id"], transfer_id=f"SIM-{seed}-{scenario}",
        scope={"batch_id": f"BATCH-{seed}", "scenario": scenario},
        contract_snapshot={"matching_keys": ["order_id"], "required_fields": ["order_id", "email", "amount"],
                           "expected_types": {"order_id": "integer", "amount": "decimal", "email": "string"},
                           "numeric_tolerances": {"amount": "0"},
                           "required_checks": ["COUNT", "KEYS", "DUPLICATES", "SCHEMA", "FIELDS", "NULLS", "BUSINESS_RULES", "CROSS_SYSTEM"],
                           "business_rules": [{"field": "amount", "operator": "gt", "value": 0}]},
        payload={"expected": pair["expected"], "actual": pair["actual"], "investigate_on_failure": True},
    )
    db.add(job)
    db.flush()
    run.job_id = job.id
    db.commit()
    db.refresh(job)
    execute_job(db, job, user["workspace_id"])
    return {"id": run.id, "status": run.status, "job_id": job.id, "scenario": scenario}


@router.get("/runs/{run_id}")
def get_run(run_id: str, db: Session = Depends(get_db), user=Depends(current_user)):
    row = db.query(SimulatorRun).filter(SimulatorRun.id == run_id).first()
    if not row:
        return {"status": "NOT_FOUND"}
    return {"id": row.id, "job_id": row.job_id, "seed": row.seed,
            "scenario_config": row.scenario_config, "status": row.status}
