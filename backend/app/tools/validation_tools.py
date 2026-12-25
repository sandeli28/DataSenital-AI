from app.validation.engine import validate_payload


def validate_payload_tool(expected: dict, actual: dict, contract: dict | None = None) -> dict:
    return validate_payload(expected, actual, contract)
