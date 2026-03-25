# app/schemas/edge.py
from pydantic import BaseModel, field_validator


class EdgeCreate(BaseModel):
    source: str
    destination: str
    latency: float

    @field_validator("latency")
    @classmethod
    def latency_must_be_positive(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("latency must be greater than 0")
        return v


class EdgeResponse(BaseModel):
    id: int
    source: str
    destination: str
    latency: float
