"""
TEST_4_FALLBACK — Subprocess test for fallback mode validation.
Run by verify_ai_pipeline.py with the model file temporarily removed.
"""
import sys
sys.path.insert(0, '.')

from app.ai.ai_worker import run_ai_pipeline
from app.database import SessionLocal
from app.models.case import Case
from app.models.ai_analysis import AIAnalysis

db = SessionLocal()
case_id = "TEST_4_FALLBACK_SUB"

# Clean slate setup
existing = db.query(Case).filter_by(case_id=case_id).first()
if not existing:
    c = Case(case_id=case_id, email="t@t.com", filename="test_normal.jpg", status="Submitted")
    db.add(c)
    db.add(AIAnalysis(case_id=case_id, processing_status="PENDING"))
    db.commit()
else:
    # Reset to PENDING so the pipeline runs again
    a = db.query(AIAnalysis).filter_by(case_id=case_id).first()
    if a:
        a.processing_status = "PENDING"
        a.inference_mode = None
        db.commit()

run_ai_pipeline(case_id, "test_normal.jpg", "image")

db.expire_all()
a = db.query(AIAnalysis).filter_by(case_id=case_id).first()
db.refresh(a)

assert a.inference_mode == "fallback", f"Expected fallback, got {a.inference_mode}"
print("TEST_4_FALLBACK OK")
db.close()
