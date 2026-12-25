def rank_hypotheses(hypotheses: list[dict]) -> list[dict]:
    rank = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
    return sorted(hypotheses, key=lambda item: rank.get(item.get("evidence_strength", "LOW"), 3))
