from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db import get_db
from app.models.case import Case
from app.utils.jwt import require_admin

router = APIRouter()

@router.get("/cases")
def get_admin_cases(admin=Depends(require_admin), db: Session = Depends(get_db)):
    from app.models.ai_analysis import AIAnalysis
    cases = db.query(Case).outerjoin(AIAnalysis, Case.case_id == AIAnalysis.case_id).order_by(AIAnalysis.effective_priority.desc().nulls_last()).all()
    return [
        {
            "id": case.id,
            "case_id": case.case_id,
            "email": case.email,
            "filename": case.filename,
            "status": case.status,
            "created_at": case.created_at.isoformat() if case.created_at else None,
            "priority_score": case.ai_analysis.effective_priority if case.ai_analysis else 30,
            "risk_level": case.ai_analysis.risk_level if case.ai_analysis else "LOW",
            "content_type": case.ai_analysis.content_type if case.ai_analysis else "NON_SEXUAL"
        }
        for case in cases
    ]
