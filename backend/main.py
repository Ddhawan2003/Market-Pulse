from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path(__file__).parent.parent / ".env")

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from db import get_db
from routers import watchlist, moves
from scheduler.daily_job import start_scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    start_scheduler()
    yield


app = FastAPI(title="Market Pulse API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(watchlist.router, prefix="/watchlist", tags=["watchlist"])
app.include_router(moves.router, prefix="/moves", tags=["moves"])


@app.post("/run-pipeline", tags=["debug"])
async def trigger_pipeline(run_date: str | None = None):
    """Manually trigger the pipeline. Pass ?run_date=YYYY-MM-DD to process a specific date."""
    from scheduler.daily_job import run_daily_pipeline
    await run_daily_pipeline(trade_date=run_date)
    return {"status": "pipeline complete", "date": run_date or "today"}


@app.get("/debug/data", tags=["debug"])
def debug_data():
    """Show counts and latest rows from every table — use to verify DB writes."""
    db = get_db()
    watchlist = db.table("watchlist").select("ticker, sector_etf, move_threshold, added_at").order("added_at", desc=True).limit(20).execute().data
    move_events = db.table("move_events").select("ticker, date, price_change_pct").order("date", desc=True).limit(20).execute().data
    causes = db.table("causes").select("event_id, rank, category, headline").order("rank").limit(40).execute().data
    ticker_history = db.table("ticker_history").select("ticker, date, close").order("date", desc=True).limit(20).execute().data
    return {
        "watchlist": {"count": len(watchlist), "rows": watchlist},
        "move_events": {"count": len(move_events), "rows": move_events},
        "causes": {"count": len(causes), "rows": causes},
        "ticker_history": {"count": len(ticker_history), "rows": ticker_history},
    }


@app.get("/health")
def health():
    return {"status": "ok"}
