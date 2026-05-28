from __future__ import annotations
import uuid
from datetime import date, datetime
from typing import Any, Optional
from pydantic import BaseModel


class WatchlistItem(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    ticker: str
    sector_etf: str
    move_threshold: float
    added_at: datetime


class WatchlistCreate(BaseModel):
    user_id: uuid.UUID
    ticker: str
    sector_etf: str
    move_threshold: float = 2.0


class MoveEvent(BaseModel):
    id: uuid.UUID
    ticker: str
    date: date
    price_change_pct: float
    spy_change_pct: Optional[float] = None
    sector_change_pct: Optional[float] = None
    yield_delta_bps: Optional[float] = None
    vix_level: Optional[float] = None
    raw_context: Optional[dict[str, Any]] = None
    created_at: datetime


class Cause(BaseModel):
    id: uuid.UUID
    event_id: uuid.UUID
    rank: int
    category: str
    confidence: Optional[float] = None
    attribution_pct: Optional[float] = None
    headline: str
    evidence: list[str]


class MoveEventWithCauses(BaseModel):
    event: MoveEvent
    causes: list[Cause]


class TickerHistory(BaseModel):
    ticker: str
    date: date
    close: float
    volume: Optional[int] = None
