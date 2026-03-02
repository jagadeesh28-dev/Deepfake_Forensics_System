import os
import cv2
import tempfile
from app.ai.image_analyzer import analyze_image, INFERENCE_MODE

def analyze_video(path: str) -> dict:
    frame_scores = []
    
    try:
        cap = cv2.VideoCapture(path)
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        if fps <= 0:
            fps = 30 # Default if unable to read properly
            
        count = 0

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            if count % fps == 0:  # 1 frame / second
                temp_fd, temp_path = tempfile.mkstemp(suffix=".jpg")
                os.close(temp_fd) # Close immediately, cv2 will overwrite
                
                try:
                    cv2.imwrite(temp_path, frame)
                    result = analyze_image(temp_path)
                    frame_scores.append(result.get("deepfake_probability", 0.05))
                except Exception as e:
                    print(f"[AI Worker] Error analyzing frame {count}: {e}")
                finally:
                    if os.path.exists(temp_path):
                        os.remove(temp_path)

            count += 1
            
            # Limit to max 60 frames (1 minute) to avoid hanging
            if len(frame_scores) >= 60:
                break

        cap.release()
    except Exception as e:
        print(f"[AI Worker] Error processing video {path}: {e}")

    avg = sum(frame_scores) / max(len(frame_scores), 1)
    
    # Sanity checks
    assert 0.0 <= avg <= 1.0, f"Invalid video tamper score {avg}"

    return {
        "frame_count": len(frame_scores),
        "tamper_score": round(avg, 3),
        "confidence": "HIGH" if avg > 0.7 else "MEDIUM" if avg > 0.4 else "LOW",
        "inference_mode": INFERENCE_MODE
    }
