def verify_report(findings: list[dict], evidence_ids: list[str], hypotheses: list[dict]) -> tuple[bool, list[str]]:
    errors = []
    valid_finding_ids = {finding["id"] for finding in findings}
    valid_evidence_ids = set(evidence_ids)
    for hypothesis in hypotheses:
        unknown_ids = set(hypothesis.get("finding_ids", hypothesis.get("affected_finding_ids", []))) - valid_finding_ids
        unknown_evidence = set(hypothesis.get("evidence_ids", [])) - valid_evidence_ids
        if unknown_ids:
            errors.append("Hypothesis references unknown finding IDs")
        if unknown_evidence:
            errors.append("Hypothesis references unknown evidence IDs")
    return not errors, errors
