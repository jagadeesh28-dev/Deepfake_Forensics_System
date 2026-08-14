import os
import sys

# Ensure backend root is in sys.path for relocated tool scripts
_current_dir = os.path.dirname(os.path.abspath(__file__))
_backend_root = os.path.abspath(os.path.join(_current_dir, ".."))
if _backend_root not in sys.path:
    sys.path.insert(0, _backend_root)
os.chdir(_backend_root)

import argparse
from app.database import SessionLocal
from app.models.model_registry import AIModelRegistry

def activate_model(version: str):
    db = SessionLocal()
    model = db.query(AIModelRegistry).filter_by(model_version=version).first()
    
    if not model:
        print(f"❌ ERROR: Model version '{version}' not found in registry. Run benchmark_model.py first.")
        db.close()
        return

    # Deactivate any currently active models to maintain one primary model
    db.query(AIModelRegistry).filter_by(is_active=True).update({"is_active": False})
    
    # Activate the target model
    model.is_active = True
    db.commit()
    
    print(f"✅ EXPLICIT ACTIVATION COMPLETE.")
    print(f"Model: {model.model_name}")
    print(f"Version: {model.model_version}")
    print(f"Hash: {model.model_hash}")
    print(f"Accuracy: {model.accuracy*100:.1f}%, ROC AUC: {model.roc_auc:.3f}")
    print("The system will now load this model during AI Forensic computations globally.")
    
    db.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Safely activate a verified Deepfake Model into production.")
    parser.add_argument("version", type=str, help="The model_version to activate (e.g., ffpp-v1)")
    args = parser.parse_args()
    
    activate_model(args.version)
