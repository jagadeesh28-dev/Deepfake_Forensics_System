from app.database import SessionLocal
from app.models.ai_analysis import AIAnalysis
import codecs

db = SessionLocal()
records = db.query(AIAnalysis).order_by(AIAnalysis.id.desc()).limit(5).all()
with codecs.open("results.txt", "w", "utf-8") as f:
    for r in records:
        f.write(f'Case: {r.case_id} \n')
        f.write(f'Status: {r.processing_status} \n')
        f.write(f'SHA: {r.sha256} \n')
        f.write(f'Deepfake: {r.deepfake_probability} \n')
        f.write(f'Error: {getattr(r, "error_message", "None")} \n')
        f.write("-" * 40 + "\n")
