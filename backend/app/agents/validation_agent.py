from app.tools.validation_tools import validate_payload_tool


def run_validation(expected: dict, actual: dict, contract: dict | None = None) -> dict:
    return validate_payload_tool(expected, actual, contract)
