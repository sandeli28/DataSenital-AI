from typing import Any
from pydantic import BaseModel, Field


class ConnectionCreate(BaseModel):
    name: str
    kind: str = "postgresql"
    host: str = "localhost"
    port: int = 5432
    db_name: str = "app"
    username: str = "readonly"
    secret: str = Field(min_length=1)


class ConnectionOut(BaseModel):
    id: str
    name: str
    kind: str
    host: str | None = None
    port: int | None = None
    db_name: str | None = None
    username: str | None = None
    status: str


class PipelineCreate(BaseModel):
    name: str
    source: dict[str, Any]
    destination: dict[str, Any]
    matching_keys: list[str]
    column_mappings: list[dict[str, str]] = []
    required_fields: list[str] = []
    expected_types: dict[str, str] = {}
    numeric_tolerances: dict[str, str] = {}
    required_checks: list[str] = [
        "COUNT", "KEYS", "DUPLICATES", "SCHEMA", "FIELDS",
        "NULLS", "BUSINESS_RULES"
    ]
    business_rules: list[dict[str, Any]] = []
    scope_field: str | None = None
    settling_period_seconds: int = 0
