import os
import sys

# Ensure backend root is in sys.path for relocated tool scripts
_current_dir = os.path.dirname(os.path.abspath(__file__))
_backend_root = os.path.abspath(os.path.join(_current_dir, ".."))
if _backend_root not in sys.path:
    sys.path.insert(0, _backend_root)
os.chdir(_backend_root)

import os
import sys
import time
import shutil
import hashlib
import json
import secrets
import pandas as pd
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import cv2

DATASET_DIR = "test_dataset"

def create_synthetic_video(filepath, is_fake=False, duration_sec=1, fps=10):
    height, width = 100, 100
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(filepath, fourcc, fps, (width, height))
    
    total_frames = duration_sec * fps
    for f in range(total_frames):
        color = (200, 100, 50) if is_fake else (50, 150, 50)
        img = Image.new("RGB", (width, height), color=color)
        d = ImageDraw.Draw(img)
        pos = (f * 5) % 80
        d.rectangle([pos, pos, pos + 20, pos + 20], fill=(255, 255, 255) if is_fake else (0, 0, 0))
        
        frame_np = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
        out.write(frame_np)
        
    out.release()

def build_test_dataset():
    print(f"[Dataset Generator] Generating Real-World Test Dataset in '{DATASET_DIR}/'...")
    if os.path.exists(DATASET_DIR):
        shutil.rmtree(DATASET_DIR)
        
    subdirs = [
        "real_images", "real_videos", "deepfake_images", "deepfake_videos",
        "manipulated_images", "duplicates", "near_duplicates", "corrupted", "metadata"
    ]
    for d in subdirs:
        os.makedirs(os.path.join(DATASET_DIR, d), exist_ok=True)
        
    records = []
    
    # 1. Real Images (50)
    for i in range(1, 51):
        filename = f"person_{i:03d}.jpg"
        filepath = os.path.join(DATASET_DIR, "real_images", filename)
        img = Image.new("RGB", (100, 100), color=(30, 40, 50))
        d = ImageDraw.Draw(img)
        d.rectangle([20, 20, 80, 80], fill=(10, 20, 30))
        img.putpixel((0, 0), (i % 255, (i * 3) % 255, (i * 7) % 255))
        img.save(filepath, format="JPEG", quality=95)
        
        sha = hashlib.sha256(open(filepath, "rb").read()).hexdigest()
        records.append({
            "filename": filename, "category": "real_images", "expected_label": "REAL",
            "expected_deepfake": False, "expected_sexual": False, "sha256": sha
        })

    # 2. Real Videos (30)
    for i in range(1, 31):
        filename = f"real_video_{i:03d}.mp4"
        filepath = os.path.join(DATASET_DIR, "real_videos", filename)
        create_synthetic_video(filepath, is_fake=False, duration_sec=1, fps=5)
        sha = hashlib.sha256(open(filepath, "rb").read()).hexdigest()
        records.append({
            "filename": filename, "category": "real_videos", "expected_label": "REAL",
            "expected_deepfake": False, "expected_sexual": False, "sha256": sha
        })

    # 3. Deepfake Images (50 - 40 non-sexual deepfakes, 10 sexual deepfakes)
    for i in range(1, 51):
        is_sexual = (i > 40)
        filename = f"deepfake_sample_{i:03d}.jpg"
        filepath = os.path.join(DATASET_DIR, "deepfake_images", filename)
        color = (250, 250, 250) if is_sexual else (220, 220, 220)
        img = Image.new("RGB", (100, 100), color=color)
        d = ImageDraw.Draw(img)
        d.rectangle([10, 10, 90, 90], fill=(255, 200, 200) if is_sexual else (180, 180, 180))
        img.putpixel((0, 0), (i % 255, 200, 150))
        img.save(filepath, format="JPEG", quality=95)
        
        sha = hashlib.sha256(open(filepath, "rb").read()).hexdigest()
        records.append({
            "filename": filename, "category": "deepfake_images",
            "expected_label": "SEXUAL" if is_sexual else "DEEPFAKE",
            "expected_deepfake": True, "expected_sexual": is_sexual, "sha256": sha
        })

    # 4. Deepfake Videos (30)
    for i in range(1, 31):
        filename = f"deepfake_video_{i:03d}.mp4"
        filepath = os.path.join(DATASET_DIR, "deepfake_videos", filename)
        create_synthetic_video(filepath, is_fake=True, duration_sec=1, fps=5)
        sha = hashlib.sha256(open(filepath, "rb").read()).hexdigest()
        records.append({
            "filename": filename, "category": "deepfake_videos", "expected_label": "DEEPFAKE",
            "expected_deepfake": True, "expected_sexual": False, "sha256": sha
        })

    # 5. Manipulated Images (20)
    base_src = os.path.join(DATASET_DIR, "real_images", "person_001.jpg")
    base_img = Image.open(base_src)
    for i in range(1, 21):
        filename = f"manipulated_{i:03d}.jpg"
        filepath = os.path.join(DATASET_DIR, "manipulated_images", filename)
        if i % 3 == 0:
            m_img = base_img.crop((10, 10, 90, 90)).resize((100, 100))
        elif i % 3 == 1:
            m_img = base_img.filter(ImageFilter.BLUR)
        else:
            enh = ImageEnhance.Brightness(base_img)
            m_img = enh.enhance(1.2)
        m_img.save(filepath, format="JPEG", quality=85)
        sha = hashlib.sha256(open(filepath, "rb").read()).hexdigest()
        records.append({
            "filename": filename, "category": "manipulated_images", "expected_label": "MANIPULATED",
            "expected_deepfake": False, "expected_sexual": False, "sha256": sha
        })

    # 6. Duplicates (20)
    for i in range(1, 21):
        src_name = f"person_{i:03d}.jpg"
        src_path = os.path.join(DATASET_DIR, "real_images", src_name)
        filename = f"duplicate_{i:03d}.jpg"
        filepath = os.path.join(DATASET_DIR, "duplicates", filename)
        shutil.copy(src_path, filepath)
        sha = hashlib.sha256(open(filepath, "rb").read()).hexdigest()
        records.append({
            "filename": filename, "category": "duplicates", "expected_label": "EXACT_DUPLICATE",
            "expected_deepfake": False, "expected_sexual": False, "sha256": sha, "original_source": src_name
        })

    # 7. Near Duplicates (20)
    for i in range(1, 21):
        src_name = f"person_{i:03d}.jpg"
        src_path = os.path.join(DATASET_DIR, "real_images", src_name)
        img = Image.open(src_path)
        img.putpixel((50, 50), (255, 255, 255))
        filename = f"near_dupe_{i:03d}.jpg"
        filepath = os.path.join(DATASET_DIR, "near_duplicates", filename)
        img.save(filepath, format="JPEG", quality=90)
        sha = hashlib.sha256(open(filepath, "rb").read()).hexdigest()
        records.append({
            "filename": filename, "category": "near_duplicates", "expected_label": "NEAR_DUPLICATE",
            "expected_deepfake": False, "expected_sexual": False, "sha256": sha, "original_source": src_name
        })

    # 8. Corrupted Files (10)
    for i in range(1, 11):
        filename = f"corrupt_{i:03d}.jpg"
        filepath = os.path.join(DATASET_DIR, "corrupted", filename)
        with open(filepath, "wb") as f:
            f.write(b"CORRUPTED_FILE_DATA_NOT_MEDIA_" + bytes([i * 13 % 256]) * 50)
        sha = hashlib.sha256(open(filepath, "rb").read()).hexdigest()
        records.append({
            "filename": filename, "category": "corrupted", "expected_label": "CORRUPTED",
            "expected_deepfake": False, "expected_sexual": False, "sha256": sha
        })

    df = pd.DataFrame(records)
    csv_path = os.path.join(DATASET_DIR, "metadata", "labels.csv")
    df.to_csv(csv_path, index=False)
    
    print(f"[Dataset Generator] Real-World Test Dataset Ready! Total files generated: {len(df)}")
    print(df['category'].value_counts())

if __name__ == "__main__":
    build_test_dataset()
