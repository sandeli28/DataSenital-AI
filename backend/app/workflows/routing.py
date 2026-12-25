def route_after_validation(status: str, findings: list[dict]) -> str:
    if status in ("FAILED", "INCONCLUSIVE"):
        return "SAVE_ERROR"
    if not findings:
        return "PASS"
    return "INVESTIGATE"
