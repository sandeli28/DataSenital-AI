from typing import Any
from app.connectors.base import BaseConnector


class JsonPayloadConnector(BaseConnector):
    def __init__(self, payload: dict[str, Any]):
        self.payload = payload

    def test_connection(self) -> dict[str, Any]:
        if not isinstance(self.payload.get("records"), list):
            return {"status": "FAILED", "safe_metadata": {"error_type": "INVALID_RECORDS"}}
        return {"status": "CONNECTED", "safe_metadata": {"record_count": len(self.payload["records"])}}
