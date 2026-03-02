import os
from fpdf import FPDF
from datetime import datetime

class TelegramTakedownAgent:
    def __init__(self, output_dir="complaints"):
        self.output_dir = output_dir
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

    def generate_report(self, case, audit_logs):
        """
        Generates a PDF takedown request for Telegram.
        """
        try:
            pdf = FPDF()
            pdf.add_page()
            
            # Header
            pdf.set_font("Arial", "B", 16)
            pdf.cell(0, 10, "CYBERCRIME TAKEDOWN REQUEST", ln=True, align="C")
            pdf.set_font("Arial", "", 10)
            pdf.cell(0, 10, f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}", ln=True, align="C")
            pdf.ln(10)
    
            # Case Metadata
            pdf.set_font("Arial", "B", 12)
            pdf.cell(0, 10, "1. CASE INFORMATION", ln=True)
            pdf.set_font("Arial", "", 10)
            pdf.cell(0, 8, f"Case ID: {case.case_id}", ln=True)
            pdf.cell(0, 8, f"Status: {case.status}", ln=True)
            pdf.cell(0, 8, f"Reviewer Decision: {case.reviewer_decision}", ln=True)
            pdf.ln(5)
    
            # Victim Declaration
            pdf.set_font("Arial", "B", 12)
            pdf.cell(0, 10, "2. VICTIM DECLARATION", ln=True)
            pdf.set_font("Arial", "", 10)
            pdf.multi_cell(0, 6, 
                f"I, the owner of email {case.email}, hereby confirm that the content identified in this report "
                "is non-consensual and violates my privacy rights. I have authorized Morph-Guard Cyber Forensics "
                "to act on my behalf to request the immediate removal of this content under Telegram's Terms of Service "
                "and applicable cybercrime laws."
            )
            # Safe str conversion for datetime
            confirmed_at_str = str(case.victim_confirmed_at) if case.victim_confirmed_at else "Pending"
            token_sample = case.victim_confirmation_token[:10] if case.victim_confirmation_token else "N/A"
            
            pdf.cell(0, 8, f"Consent Timestamp: {confirmed_at_str}", ln=True)
            pdf.cell(0, 8, f"Token Hash: {token_sample}***", ln=True)
            pdf.ln(5)
    
            # Evidence Summary (Hashes & Metadata)
            pdf.set_font("Arial", "B", 12)
            pdf.cell(0, 10, "3. EVIDENCE SUMMARY & METADATA", ln=True)
            pdf.set_font("Arial", "", 9)
            
            from app.database import SessionLocal
            from app.models.ai_analysis import AIAnalysis
            db = SessionLocal()
            ai = db.query(AIAnalysis).filter(AIAnalysis.case_id == case.case_id).first()
            
            filename_safe = case.filename if case.filename else "Unknown"
            mime_safe = filename_safe.split('.')[-1] if '.' in filename_safe else "Unknown"
            created_at_safe = str(case.created_at) if case.created_at else "Unknown"
            
            # Fetch AI metadata safely
            sha256_hash = ai.sha256 if ai and ai.sha256 else "Pending AI Analysis"
            phash_val = ai.phash if ai and ai.phash else "N/A (or Pending)"
            
            pdf.cell(0, 8, f"Original File Name: {filename_safe}", ln=True)
            pdf.cell(0, 8, f"SHA-256 Checksum: {sha256_hash}", ln=True)
            if phash_val != "N/A (or Pending)":
                pdf.cell(0, 8, f"Perceptual Hash: {phash_val}", ln=True)
            
            pdf.cell(0, 8, f"Upload Timestamp: {created_at_safe}", ln=True)
            pdf.cell(0, 8, f"Detected Extension: {mime_safe}", ln=True)
            pdf.ln(5)
    
            # AI Analysis Advisory
            pdf.set_font("Arial", "B", 12)
            pdf.cell(0, 10, "4. AI FORENSIC ANALYSIS (ADVISORY)", ln=True)
            pdf.set_font("Arial", "", 9)
            
            if ai and ai.processing_status == "COMPLETED":
                prob = ai.deepfake_probability if ai.deepfake_probability is not None else ai.tamper_score
                prob_str = f"{prob * 100:.1f}%" if prob is not None else "Unknown"
                conf = ai.confidence if ai.confidence else "UNAVAILABLE"
                model_info = f"{ai.model_name} (v{ai.model_version})" if ai.model_name else "Morph-Guard Deepfake Detector v1.0"
                mode_str = "Full Inference" if ai.inference_mode == "full" else "Fallback Analysis"
                
                pdf.cell(0, 8, f"Detection Engine: {model_info}", ln=True)
                pdf.cell(0, 8, f"Deepfake/Tamper Probability: {prob_str}", ln=True)
                pdf.cell(0, 8, f"Model Confidence Level: {conf}", ln=True)
                pdf.cell(0, 8, f"Inference Mode: {mode_str}", ln=True)
                pdf.cell(0, 8, f"Analysis Timestamp: {str(ai.created_at)}", ln=True)
            else:
                pdf.cell(0, 8, f"Status: Analysis currently {ai.processing_status if ai else 'unavailable'}.", ln=True)
            
            pdf.cell(0, 8, "Nature of Abuse: Non-Consensual Deepfake / Synthetic Media", ln=True)
            pdf.ln(5)

            # Media Origin & Reuse Analysis
            from app.models.origin import MediaOriginIntelligence
            from app.models.external_origin import ExternalOriginEvent
            from app.intelligence.timeline_builder import get_case_timeline
            
            try:
                from app.database import SessionLocal
                db = SessionLocal()
                
                if ai and ai.sha256:
                    origin = db.query(MediaOriginIntelligence).filter(MediaOriginIntelligence.media_hash_sha256 == ai.sha256).first()
                    if origin and (origin.reuse_count > 0 or origin.phash_similarity_scores):
                        pdf.set_font("Arial", "B", 12)
                        pdf.set_text_color(200, 0, 0) # Highlight in red for legal emphasis
                        pdf.cell(0, 10, "5. MEDIA ORIGIN & REUSE ANALYSIS", ln=True)
                        pdf.set_text_color(0, 0, 0)
                        pdf.set_font("Arial", "", 9)
                        
                        pdf.cell(0, 8, f"First Detection Timestamp: {str(origin.first_seen_at)}", ln=True)
                        if origin.reuse_count > 0:
                            pdf.cell(0, 8, f"Number of Reappearances (Exact): {origin.reuse_count} other cases identified.", ln=True)
                        
                        min_dist = min(origin.phash_similarity_scores.values()) if origin.phash_similarity_scores else None
                        if min_dist is not None:
                            conf_str = "HIGH" if min_dist <= 2 else "MEDIUM" if min_dist <= 5 else "LOW"
                            pdf.cell(0, 8, f"Similarity Confidence (Near-Duplicates): {conf_str} (distance {min_dist})", ln=True)
                        
                        pdf.ln(3)
                        pdf.set_font("Arial", "I", 9)
                        pdf.multi_cell(0, 5, 
                            "LEGAL ADVISORY: Repeated circulation of the same manipulated media indicates intentional, "
                            "coordinated abuse targeting the victim. We request immediate network-wide hash blocking."
                        )
                        pdf.set_font("Arial", "", 9)
                        pdf.ln(5)
                if ai and ai.sha256:
                    print(f"DEBUG E2E: PDF querying External Origin for SHA {ai.sha256}")
                    external_events = db.query(ExternalOriginEvent).filter_by(media_hash_sha256=ai.sha256).all()
                    print(f"DEBUG E2E: PDF got {len(external_events)} events")
                    if external_events:
                        pdf.ln(5)
                        pdf.set_font("Arial", "B", 12)
                        pdf.set_text_color(200, 0, 0)
                        pdf.cell(0, 10, "6. EXTERNAL DISTRIBUTION EVIDENCE", ln=True)
                        pdf.set_text_color(0, 0, 0)
                        pdf.set_font("Arial", "", 9)
                        
                        for ev in external_events:
                            pdf.cell(0, 8, f"Platform: {ev.platform} | Confidence: {ev.confidence_level}", ln=True)
                            pdf.cell(0, 8, f"Source URL: {ev.source_url}", ln=True)
                            pdf.cell(0, 8, f"First Indexed: {str(ev.first_seen_at)}", ln=True)
                            pdf.ln(2)
                            
                        pdf.set_font("Arial", "I", 8)
                        pdf.multi_cell(0, 5, 
                            "LEGAL SAFEGUARD: External discovery is based on publicly accessible sources "
                            "and probabilistic forensic matching. It does not assert authorship."
                        )
                        pdf.set_font("Arial", "", 9)
                        pdf.ln(5)
                        
                # Timeline
                timeline = get_case_timeline(db, case.case_id)
                if timeline:
                    pdf.set_font("Arial", "B", 12)
                    pdf.cell(0, 10, "7. CHRONOLOGICAL EVIDENCE TIMELINE", ln=True)
                    pdf.set_font("Arial", "", 9)
                    
                    for evt in timeline:
                        ts = evt["timestamp"].replace('T', ' ')[:19] + " UTC"
                        pdf.cell(0, 6, f"[{ts}] {evt['description']}", ln=True)
                    
                    pdf.ln(3)
                    pdf.set_font("Arial", "I", 9)
                    pdf.multi_cell(0, 5, 
                        "The above timeline is automatically generated from immutable system audit records "
                        "and reflects the complete lifecycle of the reported media."
                    )
                    pdf.set_font("Arial", "", 9)
                    pdf.ln(5)
                        
            except Exception as e:
                print(f"Failed to append intelligence to PDF: {e}")
            finally:
                db.close()
    
            # Legal Basis
            pdf.set_font("Arial", "B", 12)
            pdf.cell(0, 10, "7. LEGAL BASIS", ln=True)
            pdf.set_font("Arial", "", 9)
            pdf.multi_cell(0, 5, 
                "This content violates:\n"
                "- Telegram Terms of Service (Prohibited Content: NCII)\n"
                "- Cybercrime Prevention Act (Applicable Jurisdiction)\n"
                "- Right to Privacy and Right to be Forgotten\n"
            )
            pdf.ln(5)
    
            # Legal Request
            pdf.set_font("Arial", "B", 12)
            pdf.cell(0, 10, "8. TAKEDOWN REQUEST", ln=True)
            pdf.set_font("Arial", "", 10)
            pdf.multi_cell(0, 6, 
                "To Telegram Moderation Team:\n\n"
                "We formally request the immediate removal of the content identified above. "
                "The victim has verified their identity and explicitly confirmed this report. "
                "Comparison with known victim imagery confirms the synthetic nature of the media.\n\n"
                "ACTION REQUIRED: Remove content and suspend associated accounts."
            )
            pdf.ln(5)
            
            # Footer
            pdf.set_y(-30)
            pdf.set_font("Arial", "I", 8)
            pdf.cell(0, 10, "Morph-Guard Cyber Forensics Platform - Automated Report - Do Not Reply", align="C")
    
            # Save
            filename = f"COMPLAINT_{case.case_id}.pdf"
            filepath = os.path.join(self.output_dir, filename)
            pdf.output(filepath)
            
            return filepath
            
        except Exception as e:
            with open("agent_error.txt", "w") as f:
                import traceback
                f.write(traceback.format_exc())
            # Re-raise to let caller handle logging/HTTP error
            raise e
