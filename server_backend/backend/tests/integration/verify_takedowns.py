import os
import sys

# Ensure backend root is in sys.path for relocated test/tool scripts
_current_dir = os.path.dirname(os.path.abspath(__file__))
_backend_root = os.path.abspath(os.path.join(_current_dir, "..", ".."))
if _backend_root not in sys.path:
    sys.path.insert(0, _backend_root)
os.chdir(_backend_root)

import os
import shutil
import datetime
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from app.main import app
from app.database import SessionLocal, engine
from app.models.case import Case
from app.models.ai_analysis import AIAnalysis
from app.models.external_origin import ExternalOriginEvent
from app.models.takedown import TakedownRequest
from app.models.timeline import MediaTimelineEvent
from app.models import Base

# Initialize test DB tables
Base.metadata.create_all(bind=engine)

client = TestClient(app)

def setup_test_data(db: Session):
    # Clean previous state
    db.query(TakedownRequest).delete()
    db.query(MediaTimelineEvent).filter(MediaTimelineEvent.case_id.like("TEST_TK_%")).delete(synchronize_session=False)
    db.query(ExternalOriginEvent).filter(ExternalOriginEvent.media_hash_sha256.like("tk_hash_%")).delete(synchronize_session=False)
    db.query(AIAnalysis).filter(AIAnalysis.case_id.like("TEST_TK_%")).delete(synchronize_session=False)
    db.query(Case).filter(Case.case_id.like("TEST_TK_%")).delete(synchronize_session=False)
    db.commit()

    # TEST 1: Consent Missing
    case1 = Case(case_id="TEST_TK_NO_CONSENT", email="v1@test.com", status="PENDING", victim_confirmed_at=None)
    ai1 = AIAnalysis(case_id="TEST_TK_NO_CONSENT", sha256="tk_hash_1", risk_level="HIGH")
    ext1 = ExternalOriginEvent(media_hash_sha256="tk_hash_1", platform="TELEGRAM", source_url="t.me/1", discovery_method="MOCK")
    
    # TEST 2 & 3 & 4: CRITICAL Multi-platform, Has Consent
    case2 = Case(case_id="TEST_TK_VALID", email="v2@test.com", status="CONFIRMED", victim_confirmed_at=datetime.datetime.utcnow())
    ai2 = AIAnalysis(case_id="TEST_TK_VALID", sha256="tk_hash_2", risk_level="CRITICAL", priority_score=100)
    ext2a = ExternalOriginEvent(media_hash_sha256="tk_hash_2", platform="TELEGRAM", source_url="t.me/2", discovery_method="MOCK")
    ext2b = ExternalOriginEvent(media_hash_sha256="tk_hash_2", platform="INSTAGRAM", source_url="ig.com/2", discovery_method="MOCK")
    
    db.add_all([case1, ai1, ext1, case2, ai2, ext2a, ext2b])
    db.commit()

def run_tests():
    print("\n" + "="*60)
    print(" VERIFY: PLATFORM TAKEDOWN ENGINE ")
    print("="*60)
    
    db = SessionLocal()
    setup_test_data(db)
    
    # TEST 1: Consent Missing Gating
    print("\n[TEST 1] Consent Missing Gating")
    resp = client.post("/api/takedowns/TEST_TK_NO_CONSENT/prepare")
    assert resp.status_code == 403, f"Expected 403 Forbidden, got {resp.status_code}"
    print("PASS: Submission securely blocked due to missing victim consent.")
    
    # TEST 2 & 3: Multi-Platform Preperation
    print("\n[TEST 2 & 3] CRITICAL Case & Multi-platform Setup")
    resp2 = client.post("/api/takedowns/TEST_TK_VALID/prepare")
    assert resp2.status_code == 200, f"Expected 200 OK, got {resp2.status_code} - {resp2.text}"
    platforms = resp2.json().get("platforms", [])
    assert len(platforms) == 2, "Expected exactly 2 takedown platforms (TELEGRAM, INSTAGRAM)"
    assert "TELEGRAM" in platforms and "INSTAGRAM" in platforms
    
    # Check Evidence Bundle Generation
    bundle_resp = client.get("/api/takedowns/TEST_TK_VALID/bundle")
    assert bundle_resp.status_code == 200, "Evidence ZIP bundle not generated or downloadable"
    assert bundle_resp.headers["content-type"] in ["application/zip", "application/x-zip-compressed"]
    print("PASS: Multi-platform takedown packages prepared and ZIP bundled successfully.")
    
    # TEST 4: Retry Safety
    print("\n[TEST 4] Retry Safety (Idempotency)")
    resp_retry = client.post("/api/takedowns/TEST_TK_VALID/prepare")
    assert resp_retry.status_code == 200
    assert len(resp_retry.json().get("platforms", [])) == 0, "Expected NO new platforms created on retry"
    
    tk_requests = db.query(TakedownRequest).filter_by(case_id="TEST_TK_VALID").all()
    assert len(tk_requests) == 2, "Expected exactly 2 rows in DB even after retry"
    print("PASS: Idempotency enforced. No duplicate submissions created.")
    
    # TEST 5: Audit Replay (Submit & Timeline Validation)
    print("\n[TEST 5] Human-in-the-Loop Audit Replay")
    req_to_submit = tk_requests[0]
    sub_resp = client.post(f"/api/takedowns/{req_to_submit.id}/submit?admin_id=99&reference_id=REF-8812")
    assert sub_resp.status_code == 200
    
    # Verify DB State
    db.refresh(req_to_submit)
    assert req_to_submit.status == "SUBMITTED"
    assert req_to_submit.submitted_by == 99
    assert req_to_submit.platform_reference_id == "REF-8812"
    
    # Verify Timeline
    tl_events = db.query(MediaTimelineEvent).filter_by(case_id="TEST_TK_VALID").all()
    types = [e.event_type for e in tl_events]
    assert "TAKEDOWN_PREPARED" in types
    assert "TAKEDOWN_SUBMITTED" in types
    
    print("PASS: Explicit human submission intact. Timeline fully reconstructable.")
    
    # Cleanup
    db.close()
    if os.path.exists("evidence/TEST_TK_VALID"):
        shutil.rmtree("evidence/TEST_TK_VALID")
        
    print("\n=== All Takedown Automation Engine Tests Passed ===")

if __name__ == "__main__":
    run_tests()
