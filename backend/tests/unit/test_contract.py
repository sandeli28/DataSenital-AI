from app.validation.contract import resolve_contract


def test_contract_defaults_are_explicit():
    contract = resolve_contract(None, ["order_id"])
    assert contract["matching_keys"] == ["order_id"]
    assert "COUNT" in contract["required_checks"]
