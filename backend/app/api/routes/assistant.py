from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.models import Report
from app.security.auth import get_db, current_user

router = APIRouter(prefix="/assistant", tags=["assistant"])


@router.post("/chat")
def chat(request: dict, db: Session = Depends(get_db), user=Depends(current_user)):
    job_id = request.get("job_id")
    question = str(request.get("question", ""))[:2000]
    report = db.query(Report).filter(Report.job_id == job_id).first() if job_id else None
    if not report:
        return {"answer": "No selected report is available for this question.", "evidence_ids": []}
    return {
        "answer": f"I can only answer from the selected report. Your question was: {question}",
        "evidence_ids": [],
        "caveat": "This MVP assistant does not perform unrestricted database queries.",
    }
