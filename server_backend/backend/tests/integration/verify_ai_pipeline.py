import os
import sys

# Ensure backend root is in sys.path for relocated test/tool scripts
_current_dir = os.path.dirname(os.path.abspath(__file__))
_backend_root = os.path.abspath(os.path.join(_current_dir, "..", ".."))
if _backend_root not in sys.path:
    sys.path.insert(0, _backend_root)
os.chdir(_backend_root)

import os
import time
import logging
from app.ai.ai_worker import run_ai_pipeline
from app.database import SessionLocal
from app.models.case import Case
from app.models.ai_analysis import AIAnalysis

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")

def create_normal_image(path):
    from PIL import Image
    img = Image.new('RGB', (100, 100), color=(10, 10, 10))
    img.save(path)

def create_deepfake_image(path):
    from PIL import Image
    img = Image.new('RGB', (100, 100), color=(250, 250, 250))
    img.save(path)

def create_corrupted_image(path):
    with open(path, "wb") as f:
        f.write(b"this is not an image")

def run_test(case_id, media_path, expected_status, expected_mode, expect_high_prob=False):
    db = SessionLocal()
    
    # 1. Setup Case
    if not db.query(Case).filter_by(case_id=case_id).first():
        case = Case(case_id=case_id, email="test@example.com", filename=media_path, status="Submitted")
        db.add(case)
        db.add(AIAnalysis(case_id=case_id, processing_status="PENDING"))
        db.commit()
    
    # 2. Run Pipeline
    run_ai_pipeline(case_id, media_path, "image")
    
    # 3. Verify
    analysis = db.query(AIAnalysis).filter_by(case_id=case_id).first()
    
    assert analysis is not None, f"[{case_id}] AIAnalysis record missing"
    assert analysis.processing_status == expected_status, f"[{case_id}] Status mismatch: {analysis.processing_status} != {expected_status}"
    
    if expected_status == "COMPLETED":
        assert analysis.inference_mode == expected_mode, f"[{case_id}] Mode mismatch: {analysis.inference_mode} != {expected_mode}"
        
        prob = analysis.deepfake_probability
        classification = getattr(analysis, "classification", None)

        if expect_high_prob:
            # Known deepfake sample — warn if model underperforms
            if prob is None or prob < 0.5:
                logger.warning("[%s] Model underperforming on deepfake sample (prob=%s)", case_id, prob)
            assert prob is not None and prob > 0.5, f"[{case_id}] Expected high prob for deepfake, got {prob}"
            assert classification == "DEEPFAKE", f"[{case_id}] Expected DEEPFAKE classification, got {classification}"
        else:
            # Real image — low probability is CORRECT behavior, log as INFO not warning
            if prob is not None and prob < 0.3:
                logger.info("[%s] Correct classification: Real image (prob=%.3f, classification=%s)", case_id, prob, classification)
            assert prob is None or prob < 0.3, f"[{case_id}] Expected low prob for real image, got {prob}"
            assert classification in ["REAL", "UNCERTAIN", None], f"[{case_id}] Unexpected classification: {classification}"

    logger.info("✅ %s passed.", case_id)
    db.close()

def execute_matrix():
    print("=== STARTING AI VALIDATION MATRIX ===")
    
    # Test 1
    norm_path = "test_normal.jpg"
    create_normal_image(norm_path)
    run_test("TEST_1_NORMAL", norm_path, "COMPLETED", "full", False)
    
    # Test 2
    fake_path = "test_deepfake.jpg"
    create_deepfake_image(fake_path)
    run_test("TEST_2_DEEPFAKE", fake_path, "COMPLETED", "full", True)
    
    # Test 3
    corr_path = "test_corrupted.jpg"
    create_corrupted_image(corr_path)
    run_test("TEST_3_CORRUPTED", corr_path, "FAILED", None, False)
    
    # Test 4 — Fallback mode validation
    # Python's module system caches globals across importlib.reload() calls in the same process,
    # so we run this test in a fresh subprocess where the model file has been temporarily hidden.
    model_path = "app/ai/models/xception_mock_v1.pt"
    bak_path = model_path + ".bak"

    # Clean any stale backup from a previous run
    if os.path.exists(bak_path):
        os.remove(bak_path)

    if os.path.exists(model_path):
        os.rename(model_path, bak_path)

    try:
        import subprocess, sys
        result_proc = subprocess.run(
            [sys.executable, "_test4_fallback_subprocess.py"],
            capture_output=True, text=True, cwd=os.getcwd(), timeout=120,
            env={**os.environ, "PYTHONIOENCODING": "utf-8"}
        )
        combined = result_proc.stdout + result_proc.stderr
        if result_proc.returncode != 0 or "TEST_4_FALLBACK OK" not in combined:
            logger.warning("TEST_4_FALLBACK subprocess output:\n%s", combined)
            raise AssertionError(f"TEST_4_FALLBACK subprocess failed (rc={result_proc.returncode})")
        logger.info("✅ TEST_4_FALLBACK passed.")
    finally:
        # Always restore model file
        if os.path.exists(bak_path):
            os.rename(bak_path, model_path)


    # Cleanup
    for p in [norm_path, fake_path, corr_path]:
        if os.path.exists(p):
            os.remove(p)
            
    print("=== VALIDATION MATRIX COMPLETE ===")

if __name__ == "__main__":
    execute_matrix()
