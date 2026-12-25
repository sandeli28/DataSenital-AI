from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.models import Recommendation, Review
from app.security.auth import get_db, current_user

router = APIRouter(prefix="/recommendations", tags=["recommendations"])


@router.post("/{recommendation_id}/review")
def review(recommendation_id: str, request: dict, db: Session = Depends(get_db), user=Depends(current_user)):
    recommendation = db.query(Recommendation).filter(Recommendation.id == recommendation_id).first()
    if not recommendation:
        raise HTTPException(status_code=404, detail="Recommendation not found")
    decision = request.get("decision")
    if decision not in ("APPROVED", "REJECTED"):
        raise HTTPException(status_code=400, detail="Decision must be APPROVED or REJECTED")
    row = Review(recommendation_id=recommendation_id, reviewer_id=user["id"],
                 decision=decision, reason=request.get("reason", "")[:2000])
    db.add(row)
    db.commit()
    return {"id": row.id, "decision": decision, "reviewer": user["email"]}
