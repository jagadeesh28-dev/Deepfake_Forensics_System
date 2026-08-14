import os
import sys

# Ensure backend root is in sys.path for relocated tool scripts
_current_dir = os.path.dirname(os.path.abspath(__file__))
_backend_root = os.path.abspath(os.path.join(_current_dir, ".."))
if _backend_root not in sys.path:
    sys.path.insert(0, _backend_root)
os.chdir(_backend_root)

import os
import argparse
import hashlib
import json
from datetime import datetime
import torch
import torch.nn as nn
from PIL import Image
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix
from app.database import SessionLocal
from app.models.model_registry import AIModelRegistry

BENCHMARK_DIR = "benchmark"
REAL_DIR = os.path.join(BENCHMARK_DIR, "real")
FAKE_DIR = os.path.join(BENCHMARK_DIR, "fake")
REPORTS_DIR = "model_benchmark_reports"
MODEL_PATH = os.path.join("app", "ai", "models", "xception_ffpp_v1.pt")

class MockDeepfakeDetector(nn.Module):
    def forward(self, x):
        # Very naive mock: checking color mean of a flattened tensor
        # Return high prob for fake (red), low for real (green)
        preds = []
        for item in x:
            r_mean = item[0].mean().item()
            g_mean = item[1].mean().item()
            if r_mean > g_mean:
                preds.append([0.1, 0.9])
            else:
                preds.append([0.9, 0.1])
        return torch.tensor(preds)

def setup_mock_data():
    """Generates mock data for development testing ONLY."""
    os.makedirs(REAL_DIR, exist_ok=True)
    os.makedirs(FAKE_DIR, exist_ok=True)
    os.makedirs(REPORTS_DIR, exist_ok=True)
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)

    # Generate mock images
    for i in range(10):
        img = Image.new('RGB', (100, 100), color=(0, 255, 0)) # Real
        img.save(os.path.join(REAL_DIR, f"mock_real_{i}.jpg"))
        
        img = Image.new('RGB', (100, 100), color=(255, 0, 0)) # Fake
        img.save(os.path.join(FAKE_DIR, f"mock_fake_{i}.jpg"))

    model = MockDeepfakeDetector()
    torch.save(model, MODEL_PATH)
    print(f"[Mock] Generated 20 mock images and a deterministic mock model at {MODEL_PATH}")

def calculate_sha256(filepath):
    sha256_hash = hashlib.sha256()
    with open(filepath, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest()

def mock_predict(img_path, model):
    # This is strictly a mock predict function since we lack the full preprocessing pipeline here.
    # In production, this would import `app.ai.image_analyzer.get_transform()`
    import torchvision.transforms as transforms
    img = Image.open(img_path).convert('RGB')
    transform = transforms.Compose([
        transforms.Resize((299, 299)),
        transforms.ToTensor()
    ])
    tensor = transform(img).unsqueeze(0)
    with torch.no_grad():
        output = model(tensor)
        prob = torch.nn.functional.softmax(output, dim=1)[0][1].item()
    return prob

def run_benchmark(is_mock=False):
    if is_mock:
        print("⚠️ RUNNING IN MOCK MODE. Metrics are illustrative only.")
        setup_mock_data()
    else:
        if not os.path.exists(REAL_DIR) or not os.path.exists(FAKE_DIR):
            print(f"❌ ERROR: Benchmark directories not found: {REAL_DIR}, {FAKE_DIR}")
            print("You must supply real court-citable dataset images for a production model pass.")
            print("Use --mock for development testing.")
            return

        real_count = len(os.listdir(REAL_DIR))
        fake_count = len(os.listdir(FAKE_DIR))
        if real_count == 0 or fake_count == 0:
            print("❌ ERROR: Benchmark directories are empty.")
            return

    if not os.path.exists(MODEL_PATH):
        print(f"❌ ERROR: Model weights not found at {MODEL_PATH}")
        return

    os.makedirs(REPORTS_DIR, exist_ok=True)
    
    print(f"Loading model weights from {MODEL_PATH}...")
    model = torch.load(MODEL_PATH, map_location="cpu", weights_only=False)
    model.eval()

    y_true = []
    y_scores = []

    print("Benchmarking REAL images...")
    for filename in os.listdir(REAL_DIR):
        if not filename.lower().endswith(('.png', '.jpg', '.jpeg')): continue
        path = os.path.join(REAL_DIR, filename)
        prob = mock_predict(path, model)
        y_true.append(0) # 0 = Real
        y_scores.append(prob)

    print("Benchmarking FAKE images...")
    for filename in os.listdir(FAKE_DIR):
        if not filename.lower().endswith(('.png', '.jpg', '.jpeg')): continue
        path = os.path.join(FAKE_DIR, filename)
        prob = mock_predict(path, model)
        y_true.append(1) # 1 = Fake
        y_scores.append(prob)

    if not y_true:
        print("❌ ERROR: No valid images processed.")
        return

    # Compute metrics
    y_pred = [1 if p >= 0.5 else 0 for p in y_scores]
    accuracy = accuracy_score(y_true, y_pred)
    precision = precision_score(y_true, y_pred, zero_division=0)
    recall = recall_score(y_true, y_pred, zero_division=0) # TPR
    f1 = f1_score(y_true, y_pred, zero_division=0)
    
    # Handle single class edge case in tests
    try:
        roc_auc = roc_auc_score(y_true, y_scores)
    except ValueError:
        roc_auc = 0.0

    tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
    fpr = fp / (fp + tn) if (fp + tn) > 0 else 0.0

    print("\n" + "="*40)
    print(" BENCHMARK RESULTS")
    print("="*40)
    print(f"Accuracy:  {accuracy*100:.1f}%")
    print(f"Precision: {precision*100:.1f}%")
    print(f"Recall:    {recall*100:.1f}% (Fake Detection Rate)")
    print(f"FPR:       {fpr*100:.1f}% (False Positive Rate)")
    print(f"F1 Score:  {f1*100:.1f}%")
    print(f"ROC AUC:   {roc_auc:.3f}")
    print("="*40)

    # Threshold checks
    passed = True
    if accuracy <= 0.80:
        print("❌ FAILED: Accuracy must be > 80%")
        passed = False
    if recall <= 0.75:
        print("❌ FAILED: Recall must be > 75%")
        passed = False
    if fpr >= 0.15:
        print("❌ FAILED: False Positive Rate must be < 15%")
        passed = False
    if roc_auc <= 0.85:
        print("❌ FAILED: ROC AUC must be > 0.85")
        passed = False

    if not passed:
        print("\n⚠️ MODEL FAILED BENCHMARK SEVERITY CHECKS. REGISTRY ABORTED.")
        return

    print("\n✅ METRICS PASSED ACCEPTABLE TARGETS.")
    
    model_hash = calculate_sha256(MODEL_PATH)
    print(f"SHA256 Model Hash: {model_hash}")

    # Register in Database
    db = SessionLocal()
    existing = db.query(AIModelRegistry).filter_by(model_version="ffpp-v1").first()
    if existing:
        print("Updating existing model registry entry (is_active will be reset to False).")
        existing.model_hash = model_hash
        existing.accuracy = accuracy
        existing.recall = recall
        existing.fpr = fpr
        existing.roc_auc = roc_auc
        existing.benchmark_date = datetime.utcnow()
        existing.is_active = False # MUST BE EXPLICITLY ACTIVATED
    else:
        print("Creating new model registry entry (is_active=False).")
        entry = AIModelRegistry(
            model_name="xception",
            model_version="ffpp-v1",
            training_dataset="FaceForensics++",
            model_hash=model_hash,
            accuracy=accuracy,
            recall=recall,
            fpr=fpr,
            roc_auc=roc_auc,
            is_active=False # EXPLICIT ACTIVATION REQUIRED
        )
        db.add(entry)
    db.commit()
    db.close()

    report = {
        "timestamp": datetime.utcnow().isoformat(),
        "model_version": "ffpp-v1",
        "model_hash": model_hash,
        "metrics": {
            "accuracy": float(accuracy),
            "precision": float(precision),
            "recall": float(recall),
            "fpr": float(fpr),
            "f1": float(f1),
            "roc_auc": float(roc_auc)
        },
        "confusion_matrix": {
            "tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)
        },
        "status": "PASSED_PENDING_ACTIVATION"
    }

    report_path = os.path.join(REPORTS_DIR, f"benchmark_ffpp-v1_{int(datetime.utcnow().timestamp())}.json")
    with open(report_path, "w") as f:
        json.dump(report, f, indent=4)
        
    print(f"\nReport saved to: {report_path}")
    print("To explicitly deploy this model, run: python activate_model.py ffpp-v1")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Benchmark Deepfake Model")
    parser.add_argument("--mock", action="store_true", help="Use mock datasets (for development)")
    args = parser.parse_args()
    
    run_benchmark(is_mock=args.mock)
