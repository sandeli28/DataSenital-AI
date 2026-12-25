from app.validation.engine import validate_payload


def example_payloads():
    expected = {"records": [
        {"order_id": 101, "customer_age": 24, "email": "a@example.test", "amount": 500, "payment_status": "PAID"},
        {"order_id": 102, "customer_age": 25, "email": "b@example.test", "amount": 800, "payment_status": "PAID"},
        {"order_id": 103, "customer_age": 22, "email": "c@example.test", "amount": 600, "payment_status": "PENDING"},
    ]}
    actual = {"records": [
        {"order_id": 101, "customer_age": "24", "email": None, "amount": 5000, "payment_status": "PAID"},
        {"order_id": 102, "customer_age": 25, "email": "b@example.test", "amount": 800, "payment_status": "PAID"},
        {"order_id": 102, "customer_age": 25, "email": "b@example.test", "amount": 800, "payment_status": "PAID"},
    ]}
    return expected, actual


def test_multi_fault_results_are_localized():
    expected, actual = example_payloads()
    result = validate_payload(expected, actual, {
        "matching_keys": ["order_id"],
        "required_fields": ["email"],
        "expected_types": {"customer_age": "integer", "amount": "decimal"},
        "required_checks": ["COUNT", "KEYS", "DUPLICATES", "SCHEMA", "FIELDS", "NULLS", "BUSINESS_RULES"],
        "business_rules": [{"field": "amount", "operator": "gt", "value": 0}],
    })
    types = {finding["type"] for finding in result["findings"]}
    assert "MISSING_RECORD" in types
    assert "DUPLICATE_RECORD" in types
    assert "VALUE_MISMATCH" in types
    assert "SCHEMA_MISMATCH" in types
    assert "NULL_VALUE" in types
    assert result["integrity_status"] == "FAIL"


def test_missing_and_duplicate_can_offset_count():
    expected = {"records": [{"order_id": 1}, {"order_id": 2}]}
    actual = {"records": [{"order_id": 1}, {"order_id": 1}]}
    result = validate_payload(expected, actual)
    assert result["summary"]["source_rows"] == result["summary"]["destination_rows"]
    assert result["summary"]["missing_keys"] == 1
    assert result["summary"]["duplicate_extra_rows"] == 1
