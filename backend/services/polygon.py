import os
import httpx

# TODO: implement real Polygon.io client
# Docs: https://polygon.io/docs


async def fetch_daily_close(ticker: str, date: str) -> dict:
    """Return OHLCV data for a ticker on a given date (YYYY-MM-DD).

    TODO: GET https://api.polygon.io/v1/open-close/{ticker}/{date}?apiKey=...
    """
    _ = os.environ.get("POLYGON_API_KEY")
    return {
        "ticker": ticker,
        "date": date,
        "open": 0.0,
        "high": 0.0,
        "low": 0.0,
        "close": 0.0,
        "volume": 0,
    }


async def fetch_news(ticker: str, date: str, limit: int = 10) -> list[dict]:
    """Return recent news articles for a ticker around a given date.

    TODO: GET https://api.polygon.io/v2/reference/news?ticker={ticker}&published_utc.lte={date}&apiKey=...
    """
    _ = os.environ.get("POLYGON_API_KEY")
    return []
