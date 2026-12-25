from app.agents.rca_agent import rank_hypotheses
from app.agents.recommendation_agent import recommendations
from app.agents.investigation_agent import investigate


def run_investigation(findings: list[dict], evidence: list[dict]) -> dict:
    hypotheses, status = investigate(findings, evidence)
    if status == "UNDETERMINED":
        hypotheses = [{
            "cause": "Undetermined",
            "status": "UNDETERMINED",
            "evidence_strength": "LOW",
            "evidence_ids": [],
            "affected_finding_ids": [finding["id"] for finding in findings],
            "explanation": "The discrepancy is verified, but causal logs are not available.",
            "alternatives": [],
            "limitations": ["No relevant transfer evidence was returned."],
        }]
    return {
        "status": status,
        "hypotheses": rank_hypotheses(hypotheses),
        "recommendations": recommendations(findings),
        "tool_calls_used": len(evidence),
        "investigation_attempts": 1,
    }
