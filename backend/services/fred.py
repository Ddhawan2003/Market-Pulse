import os

# TODO: implement real FRED client
# Docs: https://fred.stlouisfed.org/docs/api/fred/


async def fetch_treasury_yield(date: str) -> float | None:
    """Return 10-year treasury yield (DGS10) for a given date.

    TODO: GET https://api.stlouisfed.org/fred/series/observations?series_id=DGS10&observation_start={date}&observation_end={date}&api_key=...
    """
    _ = os.environ.get("FRED_API_KEY")
    return None


async def fetch_vix(date: str) -> float | None:
    """Return VIX closing level (VIXCLS) for a given date.

    TODO: GET https://api.stlouisfed.org/fred/series/observations?series_id=VIXCLS&observation_start={date}&observation_end={date}&api_key=...
    """
    _ = os.environ.get("FRED_API_KEY")
    return None
