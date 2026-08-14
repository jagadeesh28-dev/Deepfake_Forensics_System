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
from app.ai.ai_worker import run_ai_pipeline
from app.database import SessionLocal
from app.models.case import Case
from app.models.ai_analysis import AIAnalysis
from app.models.origin import MediaOriginIntelligence

def create_image(path, color=(10,10,10), size=(100,100), text=None):
    from PIL import Image, ImageDraw
    img = Image.new('RGB', size, color=color)
    if text:
        draw = ImageDraw.Draw(img)
        draw.text((10, 10), text, fill=(255, 255, 255))
    img.save(path)

def clear_db():
    db = SessionLocal()
    db.query(MediaOriginIntelligence).delete()
    db.query(AIAnalysis).delete()
    db.query(Case).filter(Case.case_id.like("ORIGIN_TEST_%")).delete()
    db.commit()
    db.close()

def setup_case(db, case_id, path):
    if not db.query(Case).filter_by(case_id=case_id).first():
        case = Case(case_id=case_id, email="victim@example.com", filename=path, status="Submitted")
        db.add(case)
        db.add(AIAnalysis(case_id=case_id, processing_status="PENDING"))
        db.commit()

def run_test():
    clear_db()
    print("=== STARTING ORIGIN INTELLIGENCE MATRIX ===")
    
    # Files
    img_a = "origin_test_a.jpg"  # Original
    img_b = "origin_test_b.jpg"  # Exact Duplicate
    img_c = "origin_test_c.jpg"  # Resized (Near-duplicate)
    img_d = "origin_test_d.jpg"  # Different
    
    # Generate visually noisy images to enforce unique SHA256 hashes but varying pHash distances
    create_image(img_a, color=(150, 50, 50), text="Original Image")
    create_image(img_b, color=(150, 50, 50), text="Original Image") # Exact same layout = Exact Duplicate
    create_image(img_c, color=(150, 50, 50), text="Orignial Image") # 1 typo = near duplicate but new SHA256
    create_image(img_d, color=(20, 200, 20), text="Completely Different Image") # Distinct origin
    
    db = SessionLocal()
    
    # TEST 1 & TEST 3 (First Upload)
    print("\n[TEST 1 Setup] Uploading Source Image...")
    setup_case(db, "ORIGIN_TEST_1", img_a)
    run_ai_pipeline("ORIGIN_TEST_1", img_a, "image")
    
    record_1 = db.query(MediaOriginIntelligence).filter_by(first_seen_case_id="ORIGIN_TEST_1").first()
    assert record_1 is not None
    assert record_1.reuse_count == 0
    print("✅ Source Image registered. First-seen captured.")
    
    # TEST 1 (Exact Reupload)
    print("\n[TEST 1 Execute] Exact Duplicate Upload...")
    setup_case(db, "ORIGIN_TEST_2", img_b)
    run_ai_pipeline("ORIGIN_TEST_2", img_b, "image")
    
    db.refresh(record_1)
    assert record_1.reuse_count == 1
    assert "ORIGIN_TEST_2" in record_1.linked_case_ids
    print("✅ Exact Reupload tracked! reuse_count incremented.")
    
    # TEST 2 (Near Duplicate / Resized)
    print("\n[TEST 2] Near-Duplicate Upload...")
    setup_case(db, "ORIGIN_TEST_3", img_c)
    run_ai_pipeline("ORIGIN_TEST_3", img_c, "image")
    
    record_3 = db.query(MediaOriginIntelligence).filter_by(first_seen_case_id="ORIGIN_TEST_3").first()
    assert record_3 is not None
    assert record_3.reuse_count == 0  # It's a new exact SHA256
    
    # But it should be linked to record_1 in similarity scores!
    db.refresh(record_1)
    # Give priority to logging why the test failed
    if record_3.media_hash_sha256 not in record_1.phash_similarity_scores:
        print(f"DEBUG: record_1 similar scores: {record_1.phash_similarity_scores}")
        print(f"DEBUG: record_3 pHash: {record_3.media_phash}, SHA256: {record_3.media_hash_sha256}")
        print(f"DEBUG: record_1 pHash: {record_1.media_phash}, SHA256: {record_1.media_hash_sha256}")
    
    assert record_3.media_hash_sha256 in record_1.phash_similarity_scores
    dist = record_1.phash_similarity_scores[record_3.media_hash_sha256]
    assert dist <= 8, f"Hamming distance {dist} expected to be <= 8"
    
    # TEST 3 (Completely Different Image)
    print("\n[TEST 3] Different Image Upload...")
    setup_case(db, "ORIGIN_TEST_4", img_d)
    run_ai_pipeline("ORIGIN_TEST_4", img_d, "image")
    
    record_4 = db.query(MediaOriginIntelligence).filter_by(first_seen_case_id="ORIGIN_TEST_4").first()
    assert record_4 is not None
    assert record_4.reuse_count == 0
    assert record_1.media_hash_sha256 not in record_4.phash_similarity_scores
    print("✅ Completely Different Image correctly isolated.")
    
    # TEST 4 (Media Deletion Resilience)
    print("\n[TEST 4] Media Deletion Resilience...")
    os.remove(img_a)
    
    # Fetch from API logic simulation directly hitting DB
    del_check = db.query(MediaOriginIntelligence).filter_by(first_seen_case_id="ORIGIN_TEST_1").first()
    assert del_check is not None
    assert del_check.reuse_count == 1
    print("✅ Origin intelligence persists after physical media deletion!")
    
    # Cleanup files
    for p in [img_b, img_c, img_d]:
        if os.path.exists(p):
            os.remove(p)
            
    db.close()
    print("\n=== ALL ORIGIN MATRIX TESTS PASSED ===")

if __name__ == "__main__":
    run_test()
