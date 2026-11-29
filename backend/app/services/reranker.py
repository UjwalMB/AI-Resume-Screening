import math
import os
from typing import List, Dict, Any, Tuple, Optional
from sentence_transformers import CrossEncoder

# =========================================================
# CROSS-ENCODER RERANKER SERVICE
# Model: cross-encoder/ms-marco-MiniLM-L-6-v2
# Purpose: Deep cross-attention semantic reranking of
#          candidates and job matches after initial retrieval.
# =========================================================

MODEL_NAME = "cross-encoder/ms-marco-MiniLM-L-6-v2"
_cross_encoder_instance: Optional[CrossEncoder] = None


def get_cross_encoder() -> CrossEncoder:
    """
    Lazy singleton loader for the CrossEncoder model.
    Loads locally if cached, or downloads from HF hub.
    """
    global _cross_encoder_instance
    if _cross_encoder_instance is None:
        try:
            _cross_encoder_instance = CrossEncoder(MODEL_NAME, local_files_only=True)
        except Exception:
            _cross_encoder_instance = CrossEncoder(MODEL_NAME)
    return _cross_encoder_instance


def sigmoid(score: float) -> float:
    """
    Convert raw Cross-Encoder logit score to a 0-100 percentage scale
    using the standard logistic sigmoid function.
    """
    try:
        val = 1.0 / (1.0 + math.exp(-float(score)))
        return round(val * 100.0, 2)
    except OverflowError:
        return 100.0 if score > 0 else 0.0


def score_pair(query: str, document: str) -> float:
    """
    Score a single (query, document) pair using the Cross-Encoder.
    Returns normalized score between 0.0 and 100.0.
    """
    if not query or not document:
        return 0.0

    model = get_cross_encoder()
    raw_score = model.predict([(str(query), str(document))])[0]
    return sigmoid(raw_score)


def score_pairs(pairs: List[Tuple[str, str]]) -> List[float]:
    """
    Score multiple (query, document) pairs in a batch.
    Returns list of normalized scores (0.0 to 100.0).
    """
    if not pairs:
        return []

    model = get_cross_encoder()
    raw_scores = model.predict(pairs)
    return [sigmoid(s) for s in raw_scores]


def rerank_candidates(
    job_description: str,
    candidates: List[Dict[str, Any]],
    text_key: str = "raw_text",
    top_k: Optional[int] = None,
    hybrid_weight: float = 0.50
) -> List[Dict[str, Any]]:
    """
    Reranks a list of candidate dictionaries against a job description.

    Each candidate dict must contain `text_key` (or 'resume_text' / 'redacted_text').
    Optionally incorporates initial retrieval score if present ('score' or 'final_score').

    Parameters:
    - job_description: Text of job title, requirements, and description.
    - candidates: List of candidate records.
    - text_key: Dictionary key containing candidate text.
    - top_k: Optional limit on number of candidates returned.
    - hybrid_weight: Weight given to Cross-Encoder vs initial score (default 50/50).

    Returns:
    - Ranked list of candidate dictionaries with added:
      `initial_rank`, `cross_encoder_score`, `rerank_score`, `reranked_rank`.
    """
    if not candidates:
        return []

    model = get_cross_encoder()

    pairs = []
    for cand in candidates:
        cand_text = (
            cand.get(text_key)
            or cand.get("raw_text")
            or cand.get("redacted_text")
            or cand.get("resume_text")
            or ""
        )
        pairs.append((str(job_description), str(cand_text)[:2000]))

    raw_scores = model.predict(pairs)

    reranked = []
    for idx, (cand, raw_s) in enumerate(zip(candidates, raw_scores)):
        cand_copy = dict(cand)
        ce_score = sigmoid(raw_s)

        initial_score = float(
            cand.get("final_score")
            or cand.get("score")
            or cand.get("match_percentage")
            or ce_score
        )

        combined_score = round(
            (hybrid_weight * ce_score) + ((1.0 - hybrid_weight) * initial_score),
            2
        )

        cand_copy["initial_rank"] = idx + 1
        cand_copy["cross_encoder_score"] = ce_score
        cand_copy["rerank_score"] = combined_score
        reranked.append(cand_copy)

    # Sort descending by rerank_score
    reranked.sort(key=lambda x: x["rerank_score"], reverse=True)

    for rank, item in enumerate(reranked, start=1):
        item["reranked_rank"] = rank

    if top_k is not None:
        return reranked[:top_k]

    return reranked


def rerank_jobs(
    resume_text: str,
    jobs: List[Dict[str, Any]],
    top_k: Optional[int] = None
) -> List[Dict[str, Any]]:
    """
    Reranks job recommendation candidates using Cross-Encoder cross-attention.
    """
    if not jobs:
        return []

    model = get_cross_encoder()

    pairs = []
    for job in jobs:
        job_content = f"{job.get('title', '')}. {job.get('description', '')}. Skills: {job.get('required_skills', '')}"
        pairs.append((str(resume_text)[:2000], job_content[:2000]))

    raw_scores = model.predict(pairs)

    reranked = []
    for idx, (job, raw_s) in enumerate(zip(jobs, raw_scores)):
        job_copy = dict(job)
        ce_score = sigmoid(raw_s)
        initial_score = float(job.get("final_score") or 0.0)

        # 60% Initial Recommender (Skill + SBERT) + 40% Cross-Encoder
        blended_score = round((0.60 * initial_score) + (0.40 * ce_score), 2)

        job_copy["initial_rank"] = idx + 1
        job_copy["cross_encoder_score"] = ce_score
        job_copy["reranked_final_score"] = blended_score
        reranked.append(job_copy)

    reranked.sort(key=lambda x: x["reranked_final_score"], reverse=True)

    for rank, item in enumerate(reranked, start=1):
        item["reranked_rank"] = rank

    if top_k is not None:
        return reranked[:top_k]

    return reranked
