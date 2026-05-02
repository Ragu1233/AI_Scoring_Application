"""Pydantic models for request validation and response serialization."""

from datetime import datetime
from enum import Enum
from typing import List
from uuid import UUID

from pydantic import BaseModel, Field, field_validator


class IncomeBand(str, Enum):
    """Allowed annual income bands."""
    BELOW_2L = "<2L"
    TWO_TO_5L = "2–5L"
    FIVE_TO_10L = "5–10L"
    ABOVE_10L = ">10L"


class ScoreRequest(BaseModel):
    """Input payload for the /score endpoint."""
    land_area_acres: float = Field(..., gt=0, description="Land area in acres; must be positive")
    crop_type: str = Field(..., min_length=1, description="Any non-empty crop label")
    repayment_history_score: float = Field(..., ge=0, le=100, description="Score from 0 to 100")
    annual_income_band: IncomeBand = Field(..., description="One of: <2L, 2–5L, 5–10L, >10L")

    @field_validator("crop_type")
    @classmethod
    def crop_type_not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("crop_type must not be blank or whitespace-only")
        return v.strip()


class ScoreResponse(BaseModel):
    """Output payload returned by the /score endpoint."""
    request_id: UUID
    score: float = Field(..., ge=0, le=100)
    reason_codes: List[str] = Field(..., min_length=3, max_length=3)
    timestamp: datetime
