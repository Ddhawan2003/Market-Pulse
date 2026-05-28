import os

# TODO: implement real Financial Modeling Prep client
# Docs: https://site.financialmodelingprep.com/developer/docs


async def fetch_sector_performance(sector_etf: str, date: str) -> float | None:
    """Return the percentage change for a sector ETF on a given date.

    TODO: GET https://financialmodelingprep.com/api/v3/historical-price-full/{sector_etf}?from={date}&to={date}&apikey=...
    """
    _ = os.environ.get("FMP_API_KEY")
    return None


async def fetch_earnings_calendar(ticker: str, from_date: str, to_date: str) -> list[dict]:
    """Return earnings events for a ticker within a date range.

    TODO: GET https://financialmodelingprep.com/api/v3/earning_calendar?symbol={ticker}&from={from_date}&to={to_date}&apikey=...
    """
    _ = os.environ.get("FMP_API_KEY")
    return []
