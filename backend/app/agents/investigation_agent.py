import json
from app.agents.llm import groq_available, groq_chat


def investigate(findings: list[dict], evidence: list[dict]) -> tuple[list[dict], str]:
    if not evidence:
        return [], "UNDETERMINED"
    if not groq_available():
        types = {finding["type"] for finding in findings}
        hypotheses = []
        if "MISSING_RECORD" in types:
            hypotheses.append({
                "cause": "Incomplete batch insertion or failed commit",
                "status": "PROBABLE",
                "evidence_strength": "MEDIUM",
                "evidence_ids": [eid for item in evidence for eid in item.get("evidence_ids", [])],
                "affected_finding_ids": [f["id"] for f in findings if f["type"] == "MISSING_RECORD"],
                "explanation": "Deterministic reconciliation found missing keys; correlated evidence should be reviewed.",
                "alternatives": ["Delayed destination commit", "Incomplete source scope"],
                "limitations": ["Groq is unavailable; hypothesis is rule-based and not model-generated."],
            })
        if "DUPLICATE_RECORD" in types:
            hypotheses.append({
                "cause": "Retry reinserted an already processed record",
                "status": "POSSIBLE",
                "evidence_strength": "LOW",
                "evidence_ids": [eid for item in evidence for eid in item.get("evidence_ids", [])],
                "affected_finding_ids": [f["id"] for f in findings if f["type"] == "DUPLICATE_RECORD"],
                "explanation": "Duplicate occurrences were identified by exact key grouping.",
                "alternatives": ["Source itself contains duplicates"],
                "limitations": ["Groq is unavailable; causal confirmation is not claimed."],
            })
        if not hypotheses:
            hypotheses.append({
                "cause": "Contract mismatch or transformation error",
                "status": "POSSIBLE",
                "evidence_strength": "LOW",
                "evidence_ids": [],
                "affected_finding_ids": [f["id"] for f in findings],
                "explanation": "Findings indicate a value, schema or rule mismatch.",
                "alternatives": ["Data drift", "Configuration error"],
                "limitations": ["Groq is unavailable and available evidence is insufficient for a definitive cause."],
            })
        return hypotheses, "COMPLETED"

    prompt = (
        "Analyze only these deterministic findings and redacted evidence. "
        "Return concise JSON with hypotheses, each containing cause, status, evidence_strength, "
        "evidence_ids, affected_finding_ids, explanation, alternatives and limitations. "
        f"Findings: {findings}\nEvidence: {evidence}"
    )
    try:
        response = groq_chat(prompt)
        parsed = json.loads(response)
        model_hypotheses = parsed.get("hypotheses", []) if isinstance(parsed, dict) else parsed
        if not isinstance(model_hypotheses, list):
            return [], "UNAVAILABLE"
        if not model_hypotheses:
            return [], "UNDETERMINED"
        return model_hypotheses, "COMPLETED"
    except json.JSONDecodeError:
        return [], "UNAVAILABLE"
    except RuntimeError:
        return [], "UNAVAILABLE"
