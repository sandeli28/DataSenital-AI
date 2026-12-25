def recommendations(findings: list[dict]) -> list[dict]:
    types = {finding["type"] for finding in findings}
    recommendations = []
    if "MISSING_RECORD" in types:
        recommendations.append({
            "action": "Verify the missing key against the committed batch manifest and retry only after review.",
            "type": "CORRECTIVE",
            "requires_approval": True,
            "risk": "A non-idempotent retry may create duplicates.",
            "verification": "Re-run key reconciliation on the same transfer scope.",
        })
    if "DUPLICATE_RECORD" in types:
        recommendations.append({
            "action": "Add or verify a unique constraint and make the retry operation idempotent.",
            "type": "PREVENTIVE",
            "requires_approval": True,
            "risk": "Removing records without a provenance check may discard valid data.",
            "verification": "Re-run duplicate detection after the external pipeline correction.",
        })
    if "VALUE_MISMATCH" in types or "SCHEMA_MISMATCH" in types:
        recommendations.append({
            "action": "Review the logged mapping and transformation version for the affected fields.",
            "type": "CORRECTIVE",
            "requires_approval": True,
            "risk": "Changing mappings can affect other fields or pipelines.",
            "verification": "Revalidate exact field values and schema under the same contract.",
        })
    if not recommendations:
        recommendations.append({
            "action": "Review the validation contract and investigate the scoped discrepancy in the source and destination.",
            "type": "CORRECTIVE",
            "requires_approval": True,
            "risk": "External remediation must not bypass the approved pipeline.",
            "verification": "Run revalidation after the external fix.",
        })
    return recommendations
