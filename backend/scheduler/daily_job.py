import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler()


async def run_daily_pipeline() -> None:
    """Runs at 4:30 PM ET every weekday.

    Pipeline steps:
    1. Load all tickers from watchlist
    2. Fetch latest daily close prices via Polygon
    3. Upsert prices into ticker_history
    4. Detect moves exceeding each ticker's threshold
    5. For each move: fetch news (Polygon), macro (FRED), sector (FMP)
    6. Run LLM attribution via llm_pipeline.run_attribution
    7. Persist move_events and causes to Supabase
    """
    logger.info("Starting daily Market Pulse pipeline...")

    # TODO: implement step 1 — load watchlist tickers
    # TODO: implement step 2 — fetch closes from Polygon
    # TODO: implement step 3 — upsert ticker_history
    # TODO: implement step 4 — detect moves with move_detector.detect_moves
    # TODO: implement step 5 — fetch context (news, macro, sector)
    # TODO: implement step 6 — run llm_pipeline.run_attribution per move
    # TODO: implement step 7 — insert move_events + causes to Supabase

    logger.info("Daily pipeline complete.")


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
