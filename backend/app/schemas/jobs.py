from typing import Any
from pydantic import BaseModel, Field


class JobCreate(BaseModel):
    pipeline_id: str
    transfer_id: str
    scope: dict[str, Any] = {}
    investigate_on_failure: bool = True


class PayloadJobCreate(BaseModel):
    expected: dict[str, Any]
    actual: dict[str, Any]
    transfer_id: str | None = None
    matching_keys: list[str] = ["order_id"]
    contract: dict[str, Any] = {}
    investigate_on_failure: bool = True


class EventCreate(BaseModel):
    event_id: str
    pipeline_id: str
    transfer_id: str
    batch_id: str | None = None
    expected_records: int | None = None
    status: str = "COMPLETED"
    completed_at: str | None = None
