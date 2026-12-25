from typing import Any


DEFAULT_CHECKS = ["COUNT", "KEYS", "DUPLICATES", "SCHEMA", "FIELDS", "NULLS", "BUSINESS_RULES"]


def resolve_contract(contract: dict[str, Any] | None, matching_keys: list[str] | None = None) -> dict[str, Any]:
    contract = dict(contract or {})
    contract.setdefault("matching_keys", matching_keys or ["order_id"])
    contract.setdefault("required_fields", [])
    contract.setdefault("expected_types", {})
    contract.setdefault("column_mappings", [])
    contract.setdefault("required_checks", DEFAULT_CHECKS)
    contract.setdefault("business_rules", [])
    contract.setdefault("numeric_tolerances", {})
    contract.setdefault("scope_field", None)
    contract.setdefault("settling_period_seconds", 0)
    return contract


def extract_records(payload: dict[str, Any]) -> list[dict[str, Any]]:
    records = payload.get("records")
    if not isinstance(records, list):
        raise ValueError("Payload must contain a 'records' array")
    if not all(isinstance(record, dict) for record in records):
        raise ValueError("Every record must be a JSON object")
    return records
