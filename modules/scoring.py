from __future__ import annotations

from typing import Iterable, Mapping, Any

def compute_score(responses: Iterable[Mapping[str, Any]]) -> float:
    """
    Compute an ESG score (0–100) from question responses.

    Expected item shape:
      {'id': 'E1', 'answer': 'Yes'|'No', 'uploaded': bool, 'weight': float}

    Notes:
    - If total weight is 0 (e.g., malformed/empty question bank), returns 0.0
      instead of raising a ZeroDivisionError.
    - Negative weights are treated as 0 to avoid producing nonsensical results.
    """
    response_list = list(responses)
    weights = [max(float(r.get("weight", 0.0)), 0.0) for r in response_list]
    total_weight = sum(weights)
    if total_weight <= 0:
        return 0.0

    score = 0.0

    for r in response_list:
        weight = max(float(r.get("weight", 0.0)), 0.0)
        answer = str(r.get("answer", "No"))
        uploaded = bool(r.get("uploaded", False))

        if answer == "Yes":
            # Supporting evidence bumps "Yes" to full credit; otherwise partial credit.
            base = 1.0 if uploaded else 0.7
        else:
            base = 0.0  # "No" answers contribute nothing.

        score += base * weight

    normalized_score = (score / total_weight) * 100  # out of 100
    return round(normalized_score, 2)
