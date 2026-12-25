from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.models import Pipeline, PipelineContract
from app.schemas.pipeline import PipelineCreate
from app.security.auth import get_db, current_user

router = APIRouter(prefix="/pipelines", tags=["pipelines"])


@router.post("", status_code=201)
def create_pipeline(request: PipelineCreate, db: Session = Depends(get_db), user=Depends(current_user)):
    if not request.matching_keys:
        raise HTTPException(status_code=400, detail="At least one matching key is required")
    pipeline = Pipeline(
        workspace_id=user["workspace_id"], name=request.name,
        source_connection_id=request.source.get("connection_id"),
        destination_connection_id=request.destination.get("connection_id"),
    )
    db.add(pipeline)
    db.flush()
    config = request.model_dump()
    contract = PipelineContract(pipeline_id=pipeline.id, version=1, config=config, created_by=user["id"])
    db.add(contract)
    db.commit()
    db.refresh(pipeline)
    return {"id": pipeline.id, "name": pipeline.name, "enabled": bool(pipeline.enabled),
            "contract_version": 1, "contract": config}


@router.get("")
def list_pipelines(db: Session = Depends(get_db), user=Depends(current_user)):
    rows = db.query(Pipeline).filter(Pipeline.workspace_id == user["workspace_id"]).all()
    return [{"id": row.id, "name": row.name, "enabled": bool(row.enabled)} for row in rows]


@router.get("/{pipeline_id}")
def get_pipeline(pipeline_id: str, db: Session = Depends(get_db), user=Depends(current_user)):
    row = db.query(Pipeline).filter(Pipeline.id == pipeline_id,
                                     Pipeline.workspace_id == user["workspace_id"]).first()
    if not row:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    contract = db.query(PipelineContract).filter(PipelineContract.pipeline_id == row.id).order_by(
        PipelineContract.version.desc()).first()
    return {"id": row.id, "name": row.name, "enabled": bool(row.enabled),
            "source": row.source_connection_id, "destination": row.destination_connection_id,
            "contract": contract.config if contract else None}


@router.put("/{pipeline_id}/contract")
def update_contract(pipeline_id: str, config: dict, db: Session = Depends(get_db), user=Depends(current_user)):
    row = db.query(Pipeline).filter(Pipeline.id == pipeline_id,
                                     Pipeline.workspace_id == user["workspace_id"]).first()
    if not row:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    latest = db.query(PipelineContract).filter(PipelineContract.pipeline_id == pipeline_id).order_by(
        PipelineContract.version.desc()).first()
    version = (latest.version + 1) if latest else 1
    contract = PipelineContract(pipeline_id=pipeline_id, version=version, config=config, created_by=user["id"])
    db.add(contract)
    db.commit()
    return {"pipeline_id": pipeline_id, "version": version, "contract": config}
