from fastapi import APIRouter
from models.schemas import MoveEvent, MoveEventWithCauses
from db import get_db

router = APIRouter()


@router.get("/", response_model=list[MoveEvent])
def list_move_events(ticker: str | None = None, limit: int = 50):
    db = get_db()
    query = db.table("move_events").select("*").order("date", desc=True).limit(limit)
    if ticker:
        query = query.eq("ticker", ticker)
    result = query.execute()
    return result.data


@router.get("/{event_id}", response_model=MoveEventWithCauses)
def get_move_event(event_id: str):
    db = get_db()
    event_result = db.table("move_events").select("*").eq("id", event_id).single().execute()
    causes_result = (
        db.table("causes").select("*").eq("event_id", event_id).order("rank").execute()
    )
    return MoveEventWithCauses(event=event_result.data, causes=causes_result.data)
