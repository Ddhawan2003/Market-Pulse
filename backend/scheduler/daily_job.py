import logging
from datetime import date, timedelta

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from db import get_db
from services import polygon, fred, fmp, llm_pipeline

logger = logging.getLogger(__name__)
scheduler = AsyncIOScheduler()


def _pct(prev: float | None, curr: float | None) -> float | None:
    if prev and curr and prev != 0:
        return round((curr - prev) / prev * 100, 4)
    return None


async def run_daily_pipeline(trade_date: str | None = None) -> None:
    """
    Full end-to-end pipeline:
    1. Load watchlist tickers
    2. Fetch trade_date's and previous day's closes via Yahoo Finance
    3. Upsert closes into ticker_history
    4. Fetch shared macro context (FRED yield, VIX)
    5. For each ticker with a move >= threshold: fetch news + sector data, run LLM, persist results

    trade_date defaults to today. Pass a past date (YYYY-MM-DD) to backfill or test.
    """
    if trade_date is None:
        trade_date = date.today().isoformat()

    logger.info("Starting pipeline for %s...", trade_date)
    db = get_db()

    today = trade_date
    yesterday = (date.fromisoformat(trade_date) - timedelta(days=1)).isoformat()

    # 1 — Load watchlist
    watchlist = db.table("watchlist").select("ticker, sector_etf, move_threshold").execute().data
    if not watchlist:
        logger.info("Watchlist is empty — nothing to process.")
        return

    # 2 — Fetch closes for all tickers + SPY
    all_tickers = list({item["ticker"] for item in watchlist} | {"SPY"})
    today_closes: dict[str, float] = {}
    yesterday_closes: dict[str, float] = {}

    for ticker in all_tickers:
        try:
            bar_t = await polygon.fetch_daily_close(ticker, today)
            bar_y = await polygon.fetch_daily_close(ticker, yesterday)
            if bar_t and bar_t.get("close"):
                today_closes[ticker] = float(bar_t["close"])
            if bar_y and bar_y.get("close"):
                yesterday_closes[ticker] = float(bar_y["close"])
        except Exception as exc:
            logger.warning("Close fetch failed for %s: %s", ticker, exc)

    # 3 — Upsert into ticker_history
    history_rows = [
        {"ticker": t, "date": today, "close": c}
        for t, c in today_closes.items()
    ]
    if history_rows:
        db.table("ticker_history").upsert(history_rows, on_conflict="ticker,date").execute()
        logger.info("Upserted %d price rows.", len(history_rows))

    # 4 — Shared macro context
    yield_delta_bps: float | None = None
    vix: float | None = None
    try:
        y_today = await fred.fetch_treasury_yield(today)
        y_yest = await fred.fetch_treasury_yield(yesterday)
        if y_today is not None and y_yest is not None:
            yield_delta_bps = round((y_today - y_yest) * 100, 2)
    except Exception as exc:
        logger.warning("FRED yield fetch failed: %s", exc)
    try:
        vix = await fred.fetch_vix(today)
    except Exception as exc:
        logger.warning("FRED VIX fetch failed: %s", exc)

    spy_pct = _pct(yesterday_closes.get("SPY"), today_closes.get("SPY"))

    # 5 — Detect moves and process
    for item in watchlist:
        ticker = item["ticker"]
        threshold = float(item["move_threshold"])
        pct = _pct(yesterday_closes.get(ticker), today_closes.get(ticker))

        if pct is None or abs(pct) < threshold:
            continue

        logger.info("Move detected: %s %+.2f%% on %s", ticker, pct, today)

        try:
            await _process_move(
                db=db,
                ticker=ticker,
                trade_date=today,
                price_change_pct=pct,
                spy_pct=spy_pct,
                sector_etf=item["sector_etf"],
                yield_delta_bps=yield_delta_bps,
                vix=vix,
            )
        except Exception as exc:
            logger.error("Failed to process move for %s: %s", ticker, exc, exc_info=True)

    logger.info("Daily pipeline complete.")


async def _process_move(
    db,
    ticker: str,
    trade_date: str,
    price_change_pct: float,
    spy_pct: float | None,
    sector_etf: str,
    yield_delta_bps: float | None,
    vix: float | None,
) -> None:
    yesterday = (date.fromisoformat(trade_date) - timedelta(days=1)).isoformat()

    news, sector_pct, earnings = [], None, []
    try:
        news = await polygon.fetch_news(ticker, trade_date)
    except Exception as exc:
        logger.warning("News fetch failed for %s: %s", ticker, exc)
    try:
        sector_pct = await fmp.fetch_sector_performance(sector_etf, trade_date)
    except Exception as exc:
        logger.warning("Sector fetch failed for %s: %s", sector_etf, exc)
    try:
        earnings = await fmp.fetch_earnings_calendar(ticker, yesterday, trade_date)
    except Exception as exc:
        logger.warning("Earnings fetch failed for %s: %s", ticker, exc)

    context = llm_pipeline.build_context(
        ticker=ticker,
        date=trade_date,
        move_pct=price_change_pct,
        spy_pct=spy_pct,
        sector_pct=sector_pct,
        yield_delta_bps=yield_delta_bps,
        vix_level=vix,
        news=news,
        earnings=earnings,
    )

    try:
        causes_data = llm_pipeline.run_attribution(context)
    except Exception as exc:
        logger.error("LLM attribution failed for %s: %s", ticker, exc)
        causes_data = []

    # Upsert move_event (idempotent on ticker+date)
    result = db.table("move_events").upsert(
        {
            "ticker": ticker,
            "date": trade_date,
            "price_change_pct": price_change_pct,
            "spy_change_pct": spy_pct,
            "sector_change_pct": sector_pct,
            "yield_delta_bps": yield_delta_bps,
            "vix_level": vix,
            "raw_context": context,
        },
        on_conflict="ticker,date",
    ).execute()

    if not result.data:
        logger.error("Failed to upsert move_event for %s on %s", ticker, trade_date)
        return

    event_id = result.data[0]["id"]

    # Replace causes (idempotent re-run support)
    db.table("causes").delete().eq("event_id", event_id).execute()
    for cause in causes_data:
        db.table("causes").insert({
            "event_id": event_id,
            "rank": cause.get("rank", 1),
            "category": cause.get("category", "COMPANY_SPECIFIC"),
            "confidence": cause.get("confidence"),
            "attribution_pct": cause.get("attribution_pct"),
            "headline": cause.get("headline", ""),
            "evidence": cause.get("evidence", []),
        }).execute()

    logger.info("Persisted %d causes for %s.", len(causes_data), ticker)


def start_scheduler() -> None:
    scheduler.add_job(
        run_daily_pipeline,
        CronTrigger(
            hour=16,
            minute=30,
            timezone="America/New_York",
            day_of_week="mon-fri",
        ),
        id="daily_pipeline",
        replace_existing=True,
    )
    scheduler.start()
    logger.info("Scheduler started — daily job at 4:30 PM ET (Mon–Fri).")
