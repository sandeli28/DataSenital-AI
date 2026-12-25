from simulator.generators import generate_payload_pair
from app.validation.engine import validate_payload


def test_s7_same_counts_missing_duplicate():
    pair = generate_payload_pair(1001, "S7", 100)
    result = validate_payload(pair["expected"], pair["actual"], {
        "matching_keys": ["order_id"],
        "required_checks": ["COUNT", "KEYS", "DUPLICATES"],
    })
    assert result["summary"]["source_rows"] == result["summary"]["destination_rows"]
    assert result["integrity_status"] == "FAIL"
