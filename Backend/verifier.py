import re
from sentence_transformers import CrossEncoder

# Load once at module level — ~85MB, CPU-friendly
cross_encoder = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")


def split_into_sentences(text: str) -> list[str]:
    """Split text into individual sentences."""
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    return [s.strip() for s in sentences if len(s.strip()) > 10]


def score_claim_against_evidence(claim: str, evidence_sentences: list[str], top_k: int = 3) -> float:
    """
    Use CrossEncoder to score one claim against a list of evidence sentences.
    Returns the mean of the top-k scores (more robust than max alone).
    """
    if not evidence_sentences:
        return 0.0

    pairs = [[claim, sent] for sent in evidence_sentences]
    scores = cross_encoder.predict(pairs)  # returns raw logits

    # Sigmoid to convert logits → [0, 1]
    import numpy as np
    scores = 1 / (1 + np.exp(-scores))

    top_scores = sorted(scores, reverse=True)[:top_k]
    return float(round(np.mean(top_scores) * 100, 2))


def verify(ai_answer: str, evidence: str) -> dict:
    """
    Main verification function.
    Returns per-claim scores and an aggregate score.
    """
    claims = split_into_sentences(ai_answer)
    evidence_sentences = split_into_sentences(evidence)

    if not evidence_sentences:
        return {
            "claims": [],
            "per_claim_scores": [],
            "aggregate_score": 0.0,
            "verification": "❌ No evidence found"
        }

    per_claim_scores = []
    claim_results = []

    for claim in claims:
        score = score_claim_against_evidence(claim, evidence_sentences)
        per_claim_scores.append(score)
        claim_results.append({
            "claim": claim,
            "score": score,
            "status": classify(score)
        })

    # Aggregate: mean of per-claim scores
    aggregate = round(float(sum(per_claim_scores) / len(per_claim_scores)), 2)

    return {
        "claims": claim_results,
        "aggregate_score": aggregate,
        "verification": classify(aggregate)
    }


def classify(score: float) -> str:
    if score >= 70:
        return "✅ Verified"
    elif score >= 45:
        return "⚠️ Partially Verified"
    else:
        return "❌ Possible Hallucination"