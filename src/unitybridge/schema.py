"""The single normalised schema every source format maps onto.

Everything downstream — the store, the aggregates, the MCP tools — speaks only
`NormalizedOrder`. That is the whole point of the bridge: one shape, queried
once, regardless of how the message arrived.
"""
from __future__ import annotations

from datetime import datetime, timezone
from enum import StrEnum

from pydantic import BaseModel, Field, field_validator


class Side(StrEnum):
    BUY = "BUY"
    SELL = "SELL"


class Status(StrEnum):
    NEW = "NEW"
    PARTIAL = "PARTIAL"
    FILLED = "FILLED"
    REJECTED = "REJECTED"


class SourceFormat(StrEnum):
    FIX = "fix"
    VENUE_JSON = "venue_json"
    BROKER_CSV = "broker_csv"


class NormalizedOrder(BaseModel):
    order_id: str
    symbol: str
    venue: str
    side: Side
    quantity: int = Field(gt=0)
    price: float = Field(gt=0)
    currency: str = "EUR"
    status: Status = Status.NEW
    latency_ms: float | None = None
    source_format: SourceFormat
    event_ts: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    @field_validator("symbol", "venue")
    @classmethod
    def _upper_strip(cls, v: str) -> str:
        return v.strip().upper()
