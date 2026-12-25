from datetime import datetime
from typing import Any, Literal
from pydantic import BaseModel, Field


class ErrorResponse(BaseModel):
    error_code: str
    message: str
    correlation_id: str
