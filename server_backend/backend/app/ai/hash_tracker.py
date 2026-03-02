import hashlib
import imagehash
from PIL import Image

def sha256_hash(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()

def perceptual_hash(path: str) -> str:
    try:
        img = Image.open(path)
        return str(imagehash.phash(img))
    except Exception as e:
        print(f"[AI Worker] Error computing pHash for {path}: {e}")
        return None
