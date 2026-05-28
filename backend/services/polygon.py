import asyncio
import os
from datetime import date, timedelta

import httpx
import yfinance as yf

_BASE = "https://api.polygon.io"


def _key() -> str:
    return os.environ["POLYGON_API_KEY"]


def _yf_fetch(ticker: str, start: str, end: str):
    """Synchronous yfinance call — invoked via asyncio.to_thread."""
    return yf.Ticker(ticker).history(start=start, end=end, auto_adjust=True)


async def fetch_daily_close(ticker: str, trade_date: str) -> dict | None:
    """Return OHLCV for ticker on trade_date (YYYY-MM-DD) via Yahoo Finance.

    Yahoo Finance is free with no API key and covers all major US equities.
    Returns None if the market was closed or data is unavailable.
    """
    next_d = (date.fromisoformat(trade_date) + timedelta(days=1)).isoformat()
    df = await asyncio.to_thread(_yf_fetch, ticker, trade_date, next_d)

    if df is None or df.empty:
        return None

    row = df.iloc[0]
    return {
        "ticker": ticker,
        "date": trade_date,
        "open": float(row["Open"]),
        "high": float(row["High"]),
        "low": float(row["Low"]),
        "close": float(row["Close"]),
        "volume": int(row["Volume"]),
    }


async def fetch_news(ticker: str, trade_date: str, limit: int = 10) -> list[dict]:
    """Return news articles from Polygon published within 3 days before trade_date.

    Falls back to an empty list if the Polygon key lacks access.
    """
    from_date = (date.fromisoformat(trade_date) - timedelta(days=3)).isoformat()
    url = f"{_BASE}/v2/reference/news"
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            r = await client.get(url, params={
                "ticker": ticker,
                "published_utc.gte": f"{from_date}T00:00:00Z",
                "published_utc.lte": f"{trade_date}T23:59:59Z",
                "limit": limit,
                "order": "desc",
                "sort": "published_utc",
                "apiKey": _key(),
            })
            r.raise_for_status()
            data = r.json()
    except Exception:
        return []
    return [
        {
            "title": item.get("title"),
            "description": item.get("description"),
            "published_utc": item.get("published_utc"),
            "publisher": item.get("publisher", {}).get("name"),
        }
        for item in data.get("results", [])
    ]
