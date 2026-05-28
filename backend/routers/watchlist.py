from fastapi import APIRouter, HTTPException
from models.schemas import WatchlistItem, WatchlistCreate
from db import get_db

router = APIRouter()


@router.get("/", response_model=list[WatchlistItem])
def list_watchlist(user_id: str):
    db = get_db()
    result = db.table("watchlist").select("*").eq("user_id", user_id).execute()
    return result.data


@router.post("/", response_model=WatchlistItem, status_code=201)
def add_to_watchlist(item: WatchlistCreate):
    db = get_db()
    result = db.table("watchlist").insert(item.model_dump(mode="json")).execute()
    if not result.data:
        raise HTTPException(status_code=400, detail="Failed to insert watchlist item")
    return result.data[0]


@router.delete("/{item_id}", status_code=204)
def remove_from_watchlist(item_id: str):
    db = get_db()
    db.table("watchlist").delete().eq("id", item_id).execute()
