import imagehash
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.origin import MediaOriginIntelligence
from app.intelligence.timeline_logger import log_event

def update_origin_intelligence(db: Session, case_id: str, sha256: str, phash: str = None) -> MediaOriginIntelligence:
    """
    Updates or creates origin intelligence for a piece of media.
    Matches exact duplicates via SHA256 and finds near-duplicates via pHash Hamming distance.
    Returns the exact match record.
    """
    if not sha256:
        return None

    # 1. Exact Match via SHA256
    exact_match = db.query(MediaOriginIntelligence).filter(MediaOriginIntelligence.media_hash_sha256 == sha256).first()

    if exact_match:
        # Prevent double counting if re-run on the same case
        linked = list(exact_match.linked_case_ids)
        if case_id not in linked and case_id != exact_match.first_seen_case_id:
            exact_match.reuse_count = (exact_match.reuse_count or 0) + 1
            linked.append(case_id)
            exact_match.linked_case_ids = linked
        
            db.commit()
            db.refresh(exact_match)
            log_event(db, case_id, "REUPLOAD_DETECTED", "Media Re-upload Detected (Exact Match)", "SYSTEM", sha256, source_table="media_origin_intelligence", source_record_id=str(exact_match.id))
    else:
        # Create new origin anchor
        exact_match = MediaOriginIntelligence(
            media_hash_sha256=sha256,
            media_phash=phash,
            first_seen_case_id=case_id,
            first_seen_at=datetime.utcnow(),
            reuse_count=0,
            linked_case_ids=[],
            phash_similarity_scores={}
        )
        db.add(exact_match)
        db.commit()
        db.refresh(exact_match)
        log_event(db, case_id, "ORIGIN_DETECTED", "Media Origin Intelligence Indexed", "SYSTEM", sha256, source_table="media_origin_intelligence", source_record_id=str(exact_match.id))

    # 2. Near-Duplicate Scan via pHash (only if phash exists)
    if phash:
        try:
            target_hash = imagehash.hex_to_hash(phash)
            
            # Find all records with phash that are NOT this exact match
            candidates = db.query(MediaOriginIntelligence).filter(
                MediaOriginIntelligence.media_phash.isnot(None),
                MediaOriginIntelligence.id != exact_match.id
            ).all()
            
            for candidate in candidates:
                try:
                    cand_hash = imagehash.hex_to_hash(candidate.media_phash)
                    distance = target_hash - cand_hash
                    
                    if distance <= 8:
                        # They are near duplicates. Link them.
                        # Update the target (exact_match)'s knowledge of older candidates
                        sim_scores_exact = dict(exact_match.phash_similarity_scores)
                        if candidate.media_hash_sha256 not in sim_scores_exact:
                            sim_scores_exact[candidate.media_hash_sha256] = distance
                            exact_match.phash_similarity_scores = sim_scores_exact
                        
                        # Update the older candidate's knowledge of this new arrival
                        sim_scores_cand = dict(candidate.phash_similarity_scores)
                        if exact_match.media_hash_sha256 not in sim_scores_cand:
                            sim_scores_cand[exact_match.media_hash_sha256] = distance
                            candidate.phash_similarity_scores = sim_scores_cand
                            
                            cand_linked = list(candidate.linked_case_ids)
                            if case_id not in cand_linked:
                                cand_linked.append(case_id)
                                candidate.linked_case_ids = cand_linked
                                
                except Exception:
                    continue  # Skip if a hash is malformed
                    
            db.commit()
            
        except Exception as e:
            print(f"[Origin Intelligence] Error processing near-duplicates for {case_id}: {e}")
            db.rollback()

    return exact_match
