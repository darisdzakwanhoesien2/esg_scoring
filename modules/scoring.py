import pandas as pd

def compute_score(responses):
    """
    responses: list of dicts -> [{'id': 'E1', 'answer': 'Yes', 'uploaded': True, 'weight': 0.15}, ...]
    """
    total_weight = sum(r['weight'] for r in responses)
    score = 0

    for r in responses:
        base = 0
        if r['answer'] == "Yes":
            if r['uploaded']:
                base = 1.0    # Full score
            else:
                base = 0.7    # Partial score if no supporting doc
        else:
            base = 0.0        # Lowest score if answered No

        score += base * r['weight']

    normalized_score = (score / total_weight) * 100  # out of 100
    return round(normalized_score, 2)
