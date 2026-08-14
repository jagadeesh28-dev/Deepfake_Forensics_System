import os
import sys
import argparse
import pandas as pd
import cv2

# Ensure backend root is in sys.path
_current_dir = os.path.dirname(os.path.abspath(__file__))
_backend_root = os.path.abspath(os.path.join(_current_dir, ".."))
if _backend_root not in sys.path:
    sys.path.insert(0, _backend_root)
os.chdir(_backend_root)

def create_smdd_manifest(dataset_dir, output_csv="smdd_dataset_manifest.csv"):
    """
    Parses an SMDD (Synthetic Face Morphing Attack Detection) dataset directory
    containing 'bonafide' (authentic real faces) and 'attack' (synthetic morphs),
    and builds the standardized CSV manifest required for training and evaluation.
    """
    print(f"[SMDD Importer] Scanning directory: {dataset_dir}")
    if not os.path.exists(dataset_dir):
        print(f"[SMDD Importer] Error: Directory '{dataset_dir}' does not exist.")
        return False

    records = []
    
    # Check for subdirectories or direct images
    for root, dirs, files in os.walk(dataset_dir):
        for f in files:
            if f.lower().endswith(('.png', '.jpg', '.jpeg')):
                full_path = os.path.abspath(os.path.join(root, f))
                
                # Deduce label from filename or parent folder
                lower_path = full_path.lower()
                if "bonafide" in lower_path or "real" in lower_path or "source" in lower_path:
                    label = "bonafide"
                elif "attack" in lower_path or "morph" in lower_path or "synthetic" in lower_path:
                    label = "attack"
                else:
                    # Default assignment based on filename convention
                    label = "attack" if "morph" in f.lower() else "bonafide"

                records.append({
                    "image_path": full_path,
                    "label": label
                })

    df = pd.DataFrame(records)
    output_path = os.path.join(_backend_root, output_csv)
    df.to_csv(output_path, index=False)
    
    bonafide_count = len(df[df["label"] == "bonafide"])
    attack_count = len(df[df["label"] == "attack"])

    print(f"[SMDD Importer] Manifest successfully generated at '{output_path}'!")
    print(f"   > Total Images Cataloged : {len(df)}")
    print(f"   > Bonafide (Real) Images : {bonafide_count}")
    print(f"   > Attack (Morph) Images  : {attack_count}")
    return True

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="SMDD Synthetic Face Morphing Dataset Importer")
    parser.add_argument("--dataset_dir", type=str, default="smdd_data", help="Path to extracted SMDD dataset folder")
    parser.add_argument("--output_csv", type=str, default="smdd_dataset_manifest.csv", help="Output CSV file path")
    args = parser.parse_args()
    
    create_smdd_manifest(args.dataset_dir, args.output_csv)
