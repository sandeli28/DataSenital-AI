from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from typing import Any

from app.validation.contract import extract_records, resolve_contract


def python_type(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, int):
        return "integer"
    if isinstance(value, float):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        return "array"
    if isinstance(value, dict):
        return "object"
    return type(value).__name__


def key_tuple(record: dict[str, Any], keys: list[str]) -> tuple | None:
    if any(key not in record or record[key] is None for key in keys):
        return None
    return tuple(record[key] for key in keys)


def canonical_mapping(record: dict[str, Any], contract: dict[str, Any]) -> dict[str, Any]:
    result = dict(record)
    for mapping in contract.get("column_mappings", []):
        source = mapping.get("source")
        destination = mapping.get("destination")
        if source in record:
            result[destination] = record[source]
    return result


def decimal_equal(expected: Any, actual: Any, tolerance: str = "0") -> bool:
    try:
        exp = Decimal(str(expected))
        act = Decimal(str(actual))
        tol = Decimal(str(tolerance))
        return abs(exp - act) <= tol
    except (InvalidOperation, ValueError, TypeError):
        return False


def validate_payload(expected_payload: dict[str, Any], actual_payload: dict[str, Any],
                     contract_input: dict[str, Any] | None = None,
                     matching_keys: list[str] | None = None) -> dict[str, Any]:
    contract = resolve_contract(contract_input, matching_keys)
    keys = contract["matching_keys"]
    expected = extract_records(expected_payload)
    actual = extract_records(actual_payload)

    expected_mapped = [canonical_mapping(row, contract) for row in expected]
    actual_mapped = [canonical_mapping(row, contract) for row in actual]

    exp_key_counts = Counter(key_tuple(row, keys) for row in expected_mapped if key_tuple(row, keys) is not None)
    act_key_counts = Counter(key_tuple(row, keys) for row in actual_mapped if key_tuple(row, keys) is not None)
    missing_keys = sorted(set(exp_key_counts) - set(act_key_counts))
    unexpected_keys = sorted(set(act_key_counts) - set(exp_key_counts))
    duplicate_keys = [key for key, count in act_key_counts.items() if count > 1]

    findings = []
    checks = []
    required_checks = set(contract["required_checks"])

    def check(check_type: str, outcome: str, counts: dict, coverage: dict, error_code: str | None = None):
        checks.append({
            "check_type": check_type,
            "outcome": outcome,
            "counts": counts,
            "coverage": coverage,
            "error_code": error_code,
            "duration_ms": 0,
        })

    if "COUNT" in required_checks:
        diff = len(actual) - len(expected)
        outcome = "PASS" if len(actual) == len(expected) else "FAIL"
        check("COUNT", outcome, {"source": len(expected), "destination": len(actual), "signed_difference": diff},
              {"source_rows": len(expected), "destination_rows": len(actual)})

    if "KEYS" in required_checks:
        if missing_keys or unexpected_keys:
            outcome = "FAIL"
            for key in missing_keys:
                findings.append({"id": f"F{len(findings)+1}", "type": "MISSING_RECORD", "record_key": key,
                                 "severity": "HIGH", "details": {"occurrences": 0}})
            for key in unexpected_keys:
                findings.append({"id": f"F{len(findings)+1}", "type": "UNEXPECTED_RECORD", "record_key": key,
                                 "severity": "HIGH", "details": {"occurrences": act_key_counts[key]}})
        else:
            outcome = "PASS"
        check("KEYS", outcome,
              {"missing": len(missing_keys), "unexpected": len(unexpected_keys),
               "source_unique": len(exp_key_counts), "destination_unique": len(act_key_counts)},
              {"missing_keys": missing_keys[:100], "unexpected_keys": unexpected_keys[:100], "truncated": len(missing_keys) + len(unexpected_keys) > 100})

    if "DUPLICATES" in required_checks:
        duplicate_extra = sum(act_key_counts[key] - 1 for key in duplicate_keys)
        if duplicate_extra:
            for key in duplicate_keys:
                findings.append({"id": f"F{len(findings)+1}", "type": "DUPLICATE_RECORD",
                                 "record_key": key, "severity": "MEDIUM",
                                 "details": {"occurrences": act_key_counts[key], "extra_occurrences": act_key_counts[key] - 1}})
        outcome = "FAIL" if duplicate_extra else "PASS"
        check("DUPLICATES", outcome, {"duplicate_extra_rows": duplicate_extra, "duplicate_keys": len(duplicate_keys)},
              {"duplicate_keys": duplicate_keys[:100], "truncated": len(duplicate_keys) > 100})

    exp_by_key = defaultdict(list)
    act_by_key = defaultdict(list)
    for row in expected_mapped:
        if key_tuple(row, keys):
            exp_by_key[key_tuple(row, keys)].append(row)
    for row in actual_mapped:
        if key_tuple(row, keys):
            act_by_key[key_tuple(row, keys)].append(row)

    if "SCHEMA" in required_checks:
        schema_findings = 0
        for key, exp_rows in exp_by_key.items():
            if len(exp_rows) != 1 or key not in act_by_key or len(act_by_key[key]) != 1:
                continue
            exp_row, act_row = exp_rows[0], act_by_key[key][0]
            for field, expected_type in contract["expected_types"].items():
                actual_type = python_type(act_row.get(field))
                type_compatible = (
                    (expected_type == "integer" and isinstance(act_row.get(field), int) and not isinstance(act_row.get(field), bool))
                    or (expected_type == "decimal" and isinstance(act_row.get(field), (int, float)))
                    or (expected_type == "number" and isinstance(act_row.get(field), (int, float)))
                    or (expected_type == "string" and isinstance(act_row.get(field), str))
                    or (expected_type == "boolean" and isinstance(act_row.get(field), bool))
                )
                if not type_compatible:
                    schema_findings += 1
                    findings.append({"id": f"F{len(findings)+1}", "type": "SCHEMA_MISMATCH",
                                     "record_key": key, "field": field, "severity": "HIGH",
                                     "redacted_expected": expected_type, "redacted_actual": actual_type,
                                     "details": {"expected_type": expected_type, "actual_type": actual_type}})
        check("SCHEMA", "FAIL" if schema_findings else "PASS",
              {"schema_mismatches": schema_findings}, {"fields_checked": len(contract["expected_types"])})

    if "FIELDS" in required_checks:
        field_mismatches = 0
        for key, exp_rows in exp_by_key.items():
            if len(exp_rows) != 1 or key not in act_by_key or len(act_by_key[key]) != 1:
                continue
            exp_row, act_row = exp_rows[0], act_by_key[key][0]
            fields = set(exp_row) | set(act_row)
            for field in sorted(fields - set(keys)):
                if exp_row.get(field) == act_row.get(field):
                    continue
                equal = decimal_equal(exp_row.get(field), act_row.get(field),
                                      contract["numeric_tolerances"].get(field, "0"))
                if equal:
                    continue
                field_mismatches += 1
                findings.append({"id": f"F{len(findings)+1}", "type": "VALUE_MISMATCH",
                                 "record_key": key, "field": field, "severity": "MEDIUM",
                                 "redacted_expected": exp_row.get(field), "redacted_actual": act_row.get(field),
                                 "details": {}})
        check("FIELDS", "FAIL" if field_mismatches else "PASS",
              {"field_mismatches": field_mismatches},
              {"matched_records_compared": sum(1 for k in exp_by_key if k in act_by_key)})

    if "NULLS" in required_checks:
        null_findings = 0
        for key, rows in act_by_key.items():
            if len(rows) != 1:
                continue
            for field in contract["required_fields"]:
                if field not in rows[0] or rows[0][field] is None:
                    null_findings += 1
                    findings.append({"id": f"F{len(findings)+1}", "type": "NULL_VALUE",
                                     "record_key": key, "field": field, "severity": "HIGH",
                                     "redacted_expected": "present", "redacted_actual": rows[0].get(field),
                                     "details": {"policy": "required"}})
        check("NULLS", "FAIL" if null_findings else "PASS",
              {"null_required_findings": null_findings},
              {"required_fields": contract["required_fields"]})

    if "BUSINESS_RULES" in required_checks:
        violations = 0
        allowed_operators = {"eq", "ne", "gt", "gte", "lt", "lte", "in", "not_in", "required"}
        for row in actual_mapped:
            key = key_tuple(row, keys)
            for rule in contract["business_rules"]:
                operator = rule.get("operator")
                field = rule.get("field")
                value = row.get(field)
                if operator not in allowed_operators:
                    check("BUSINESS_RULES", "ERROR", {"rule_violations": 0},
                          {"reason": f"Unknown operator: {operator}"}, "INVALID_RULE")
                    break
                passed = True
                if operator == "required":
                    passed = field in row and row[field] is not None
                elif operator == "eq":
                    passed = value == rule.get("value")
                elif operator == "ne":
                    passed = value != rule.get("value")
                elif operator == "gt":
                    passed = isinstance(value, (int, float)) and value > rule["value"]
                elif operator == "gte":
                    passed = isinstance(value, (int, float)) and value >= rule["value"]
                elif operator == "lt":
                    passed = isinstance(value, (int, float)) and value < rule["value"]
                elif operator == "lte":
                    passed = isinstance(value, (int, float)) and value <= rule["value"]
                elif operator == "in":
                    passed = value in rule["value"]
                elif operator == "not_in":
                    passed = value not in rule["value"]
                if not passed:
                    violations += 1
                    findings.append({"id": f"F{len(findings)+1}", "type": "RULE_VIOLATION",
                                     "record_key": key, "field": field, "severity": "MEDIUM",
                                     "redacted_expected": rule, "redacted_actual": value,
                                     "details": {"operator": operator}})
            else:
                continue
            break
        if not any(c["check_type"] == "BUSINESS_RULES" for c in checks):
            check("BUSINESS_RULES", "FAIL" if violations else "PASS",
                  {"rule_violations": violations},
                  {"rules_checked": len(contract["business_rules"]), "rows_checked": len(actual)})

    if "CROSS_SYSTEM" in required_checks:
        cross_findings = 0
        for key, exp_rows in exp_by_key.items():
            if len(exp_rows) != 1 or key not in act_by_key or len(act_by_key[key]) != 1:
                continue
            exp_row, act_row = exp_rows[0], act_by_key[key][0]
            for field in sorted(set(exp_row) & set(act_row)):
                if exp_row[field] != act_row[field]:
                    cross_findings += 1
                    findings.append({"id": f"F{len(findings)+1}", "type": "DATA_INCONSISTENCY",
                                     "record_key": key, "field": field, "severity": "MEDIUM",
                                     "redacted_expected": exp_row[field], "redacted_actual": act_row[field],
                                     "details": {"scope": "cross_system"}})
        check("CROSS_SYSTEM", "FAIL" if cross_findings else "PASS",
              {"inconsistencies": cross_findings}, {"matched_records": len(exp_by_key)})

    affected_keys = len({repr(f["record_key"]) for f in findings if f.get("record_key") is not None})
    integrity_status = "PASS" if not findings and all(c["outcome"] != "ERROR" for c in checks) else (
        "INCONCLUSIVE" if any(c["outcome"] in ("ERROR", "SKIPPED") for c in checks) and not findings else "FAIL"
    )

    return {
        "schema_version": "1.0",
        "execution_status": "COMPLETED",
        "integrity_status": integrity_status,
        "contract": contract,
        "summary": {
            "source_rows": len(expected),
            "destination_rows": len(actual),
            "source_unique_keys": len(exp_key_counts),
            "destination_unique_keys": len(act_key_counts),
            "missing_keys": len(missing_keys),
            "duplicate_extra_rows": sum(act_key_counts[key] - 1 for key in duplicate_keys),
            "unexpected_keys": len(unexpected_keys),
            "affected_unique_records": affected_keys,
        },
        "checks": checks,
        "findings": findings,
    }
