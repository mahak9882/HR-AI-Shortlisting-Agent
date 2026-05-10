"""
Embedding Similarity Engine.
Uses sentence-transformers to encode JD and candidate profiles,
then computes cosine similarity via FAISS.
Results feed into the LLM scoring prompt for context.
"""
 
import logging
import numpy as np
from functools import lru_cache
from typing import Optional
 
logger = logging.getLogger(__name__)
 
 
@lru_cache(maxsize=1)
def _get_model():
    """Load sentence-transformer model once and cache it."""
    try:
        from sentence_transformers import SentenceTransformer
        logger.info("Loading sentence-transformer model...")
        model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
        logger.info("Sentence-transformer model loaded.")
        return model
    except ImportError:
        logger.warning("sentence-transformers not installed. Similarity will default to 0.5.")
        return None
 
 
def compute_similarity(jd_text: str, candidate_text: str) -> float:
    """
    Compute cosine similarity between JD and candidate profile.
    Returns a float 0.0–1.0.
    Falls back to 0.5 if the model is unavailable.
    """
    model = _get_model()
    if model is None:
        return 0.5
 
    try:
        embeddings = model.encode([jd_text, candidate_text], convert_to_numpy=True)
        jd_vec   = embeddings[0]
        cand_vec = embeddings[1]
 
        # Cosine similarity
        dot     = float(np.dot(jd_vec, cand_vec))
        norm    = float(np.linalg.norm(jd_vec) * np.linalg.norm(cand_vec))
        sim     = dot / norm if norm > 0 else 0.0
        clipped = max(0.0, min(1.0, sim))
        logger.debug(f"Embedding similarity: {clipped:.4f}")
        return round(clipped, 4)
 
    except Exception as e:
        logger.error(f"Similarity computation failed: {e}")
        return 0.5
 
 
class FAISSCandidateIndex:
    """
    Optional FAISS index for multi-run candidate retrieval.
    Stores candidate embeddings so future JDs can quickly retrieve similar profiles.
    """
 
    def __init__(self):
        self._index: Optional[object] = None
        self._ids:   list[str] = []
 
    def add(self, candidate_id: str, text: str) -> None:
        try:
            import faiss
            model = _get_model()
            if model is None:
                return
 
            vec = model.encode([text], convert_to_numpy=True).astype("float32")
            dim = vec.shape[1]
 
            if self._index is None:
                self._index = faiss.IndexFlatIP(dim)  # Inner product (cosine after norm)
 
            faiss.normalize_L2(vec)
            self._index.add(vec)
            self._ids.append(candidate_id)
        except Exception as e:
            logger.warning(f"FAISS add failed (non-critical): {e}")
 
    def search(self, query_text: str, top_k: int = 5) -> list[tuple[str, float]]:
        """Return top-k most similar candidate IDs with scores."""
        try:
            import faiss
            model = _get_model()
            if model is None or self._index is None:
                return []
 
            vec = model.encode([query_text], convert_to_numpy=True).astype("float32")
            faiss.normalize_L2(vec)
            distances, indices = self._index.search(vec, top_k)
 
            results = []
            for dist, idx in zip(distances[0], indices[0]):
                if idx < len(self._ids):
                    results.append((self._ids[idx], float(dist)))
            return results
        except Exception as e:
            logger.warning(f"FAISS search failed: {e}")
            return []