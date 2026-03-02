import os
from PIL import Image
import numpy as np

def _hash_to_float(hash_str: str) -> float:
    """Helper to get a deterministic 0.0-1.0 float from a string."""
    if not hash_str:
        return 0.1
    # Simple deterministic hash fraction
    return (sum(ord(c) for c in hash_str) % 100) / 100.0

def _deterministic_mock_nsfw(img: Image.Image, path: str) -> float:
    """Mock ONNX NSFW classifier. Deterministic based on file path and basic image stats."""
    # Use image size and path to generate a deterministic output
    base = _hash_to_float(path)
    if img:
        # e.g., if image is very bright, adjust
        base = (base + (img.width % 100)/100.0) / 2
    return round(base, 2)

def _deterministic_mock_clip(img: Image.Image, path: str) -> float:
    """Mock CLIP semantic layer. Evaluates prompts: sexually explicit content, nudity, intimate image."""
    base = _hash_to_float(path + "_clip")
    return round(base, 2)

def _heuristic_skin_check(img: Image.Image, face_count: int) -> float:
    """Heuristic Skin & Pose Check. If face_count > 0, estimate exposed skin."""
    if face_count <= 0:
        return 0.0
    # True skin detection requires HSV thresholding. Here we just mock based on face count.
    base = min(1.0, face_count * 0.15)
    return round(base, 2)

def classify_content(path: str, face_count: int = 0) -> dict:
    """
    Fuses multiple layers of sexual/intimate content detection.
    Layer 1: NSFW ONNX Classifier (Mock)
    Layer 2: CLIP Semantic Layer (Mock)
    Layer 3: Heuristic Skin & Pose Check
    """
    try:
        if os.path.exists(path):
            img = Image.open(path).convert("RGB")
        else:
            img = None
    except Exception:
        img = None
        
    try:
        # Layer 1
        nsfw_probability = _deterministic_mock_nsfw(img, path)
        
        # Layer 2
        semantic_sexual_score = _deterministic_mock_clip(img, path)
        
        # Layer 3
        heuristic_score = _heuristic_skin_check(img, face_count)
        
        # FUSION LOGIC (Deterministic)
        sexual_probability = (
            (0.5 * nsfw_probability) +
            (0.3 * semantic_sexual_score) +
            (0.2 * heuristic_score)
        )
        
        # Thresholds
        if sexual_probability >= 0.75:
            content_type = "SEXUAL"
        elif sexual_probability >= 0.45:
            content_type = "UNCERTAIN"
        else:
            content_type = "NON_SEXUAL"
            
        return {
            "status": "COMPLETED",
            "nsfw_probability": nsfw_probability,
            "semantic_sexual_score": semantic_sexual_score,
            "heuristic_score": heuristic_score,
            "sexual_probability": sexual_probability,
            "content_type": content_type,
            "content_model_name": "hybrid-mock-classifier",
            "content_model_version": "v1.0"
        }
        
    except Exception as e:
        print(f"[Content Classifier] Failed to classify content: {e}")
        return {
            "status": "FAILED",
            "sexual_probability": 0.0,
            "content_type": "NON_SEXUAL",
            "content_model_name": "fallback",
            "content_model_version": "v0"
        }
