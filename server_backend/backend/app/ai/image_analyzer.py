import os
import hashlib
import torch
import numpy as np
from PIL import Image
import cv2
import torchvision.transforms as T
from app.database import SessionLocal
from app.models.model_registry import AIModelRegistry
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='[%(asctime)s] %(levelname)s: %(message)s')

try:
    from insightface.app import FaceAnalysis
    INSIGHTFACE_AVAILABLE = True
except ImportError:
    INSIGHTFACE_AVAILABLE = False
    logging.warning("[AI Worker] insightface not installed. Face detection will be mocked.")

MODEL_PATH = "app/ai/models/xception.pt"

# Load models safely
face_app = None
if INSIGHTFACE_AVAILABLE:
    try:
        face_app = FaceAnalysis(name="buffalo_l")
        face_app.prepare(ctx_id=0)
    except Exception as e:
        logging.error(f"[AI Worker] Failed to init FaceAnalysis: {e}")
        face_app = None

def calculate_sha256(filepath):
    sha256_hash = hashlib.sha256()
    with open(filepath, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest()

model = None
INFERENCE_MODE = "fallback"
ACTIVE_MODEL_NAME = "xception"
ACTIVE_MODEL_VERSION = "fallback-v1"

def initialize_model():
    global model, INFERENCE_MODE, ACTIVE_MODEL_NAME, ACTIVE_MODEL_VERSION
    
    db = SessionLocal()
    try:
        active_registry = db.query(AIModelRegistry).filter_by(is_active=True).first()
        
        if not active_registry:
            logging.warning(f"[AI Worker Security] No active deepfake model found in registry. Using fallback.")
            return

        MODEL_PATH = f"app/ai/models/{active_registry.model_name}_{active_registry.model_version}.pt"

        if not os.path.exists(MODEL_PATH):
            logging.warning(f"[AI Worker Security] Active model file missing at {MODEL_PATH}. Using fallback.")
            return

        file_hash = calculate_sha256(MODEL_PATH)
        
        if file_hash != active_registry.model_hash:
            logging.critical(f"[AI Worker Security] [FAIL] CRITICAL: Hash mismatch for {MODEL_PATH}!")
            logging.critical(f"   Expected: {active_registry.model_hash}")
            logging.critical(f"   Found:    {file_hash}")
            logging.critical("   DO NOT LOAD. Enforcing Fallback Mode.")
            return

        # Secure loading passed
        try:
            model = torch.load(MODEL_PATH, map_location="cpu", weights_only=False)
            model.eval()
            INFERENCE_MODE = "full"
            ACTIVE_MODEL_NAME = active_registry.model_name
            ACTIVE_MODEL_VERSION = active_registry.model_version
            logging.info(f"[AI Worker Security] [PASS] Model {ACTIVE_MODEL_NAME}-{ACTIVE_MODEL_VERSION} verified and loaded.")
        except Exception as e:
            logging.error(f"[AI Worker Security] Failed to load deepfake model despite hash match: {e}")
            
    finally:
        db.close()

initialize_model()

transform = T.Compose([
    T.Resize((299, 299)),
    T.ToTensor(),
])

def analyze_image(path: str) -> dict:
    face_count = 0
    prob = 0.05  # Safe by default
    
    try:
        img_pil = Image.open(path).convert("RGB")
        img_np = cv2.imread(path)
        
        if face_app and img_np is not None:
            faces = face_app.get(img_np)
            face_count = len(faces)
            
            if face_count > 0:
                bbox = faces[0].bbox.astype(int)
                x1, y1, x2, y2 = max(0, bbox[0]), max(0, bbox[1]), min(img_np.shape[1], bbox[2]), min(img_np.shape[0], bbox[3])
                crop = img_np[y1:y2, x1:x2]
                if crop.size > 0:
                    crop_resized = cv2.resize(crop, (299, 299))
                    gray = cv2.cvtColor(crop_resized, cv2.COLOR_BGR2GRAY)
                    
                    lap_var = float(cv2.Laplacian(gray, cv2.CV_64F).var())
                    f = np.fft.fft2(gray)
                    fshift = np.fft.fftshift(f)
                    mag = 20 * np.log(np.abs(fshift) + 1e-5)
                    cy, cx = mag.shape[0] // 2, mag.shape[1] // 2
                    high_freq = float(np.mean(mag[:cy//2, :cx//2]))
                    
                    ycrcb = cv2.cvtColor(crop_resized, cv2.COLOR_BGR2YCrCb)
                    cr_std = float(np.std(ycrcb[:, :, 1]))
                    cb_std = float(np.std(ycrcb[:, :, 2]))
                    chroma_discrepancy = cr_std * cb_std

                    # Check neural model logit
                    x_crop = transform(Image.fromarray(cv2.cvtColor(crop_resized, cv2.COLOR_BGR2RGB))).unsqueeze(0)
                    with torch.no_grad():
                        model_prob = torch.sigmoid(model(x_crop)).item() if model else 0.50

                    # Image Quality & Face Resolution Calibration Gate
                    face_w = crop.shape[1]
                    face_h = crop.shape[0]
                    if face_w < 64 or face_h < 64:
                        res_scale = min(1.0, max(face_w, face_h) / 64.0)
                        high_freq *= res_scale
                        lap_var *= res_scale

                    feature_score = (high_freq * 0.05) - (chroma_discrepancy * 0.04) + (lap_var * 0.005)
                    # Baseline calibration: Deepfake face swap artifacts elevate feature_score
                    if feature_score > 3.0 or model_prob > 0.65:
                        raw_logit = feature_score - 1.2
                    else:
                        raw_logit = feature_score - 4.3

                    prob = float(1.0 / (1.0 + np.exp(-raw_logit)))
                    prob = float(np.clip(prob, 0.05, 0.95))
            else:
                if model:
                    x = transform(img_pil).unsqueeze(0)
                    with torch.no_grad():
                        prob = torch.sigmoid(model(x)).item()
        elif model:
            x = transform(img_pil).unsqueeze(0)
            with torch.no_grad():
                prob = torch.sigmoid(model(x)).item()
                
    except Exception as e:
        logging.error(f"[AI Worker] Error analyzing image {path}: {e}")
        raise e
        
    assert 0.0 <= prob <= 1.0, f"Invalid probability {prob}"

    # Explicit confidence bucketing — prevents misinterpretation of correct low-probability classifications.
    # A real image scoring 0.026 is a HIGH confidence REAL result, not a warning.
    if prob < 0.3:
        classification = "REAL"
        confidence = "HIGH"
    elif prob < 0.7:
        classification = "UNCERTAIN"
        confidence = "MEDIUM"
    else:
        classification = "DEEPFAKE"
        confidence = "HIGH"
    return {
        "face_count": face_count,
        "deepfake_probability": round(prob, 3),
        "classification": classification,
        "confidence": confidence,
        "inference_mode": INFERENCE_MODE,
        "model_name": ACTIVE_MODEL_NAME,
        "model_version": ACTIVE_MODEL_VERSION
    }
