import asyncio
from datetime import date, timedelta

import pandas as pd
import yfinance as yf


def _fetch_history(ticker: str, start: str, end: str):
    return yf.Ticker(ticker).history(start=start, end=end, auto_adjust=True)


async def fetch_sector_performance(sector_etf: str, trade_date: str) -> float | None:
    """Return the close-to-close % change for a sector ETF on trade_date via Yahoo Finance."""
    start = (date.fromisoformat(trade_date) - timedelta(days=7)).isoformat()
    end = (date.fromisoformat(trade_date) + timedelta(days=1)).isoformat()

    def _compute():
        df = _fetch_history(sector_etf, start, end)
        if df is None or len(df) < 2:
            return None
        df.index = df.index.normalize()
        target = pd.Timestamp(trade_date)
        if target not in df.index:
            return None
        idx = df.index.get_loc(target)
        if idx == 0:
            return None
        prev_close = float(df.iloc[idx - 1]["Close"])
        curr_close = float(df.iloc[idx]["Close"])
        if prev_close == 0:
            return None
        return round((curr_close - prev_close) / prev_close * 100, 4)

    return await asyncio.to_thread(_compute)


async def fetch_earnings_calendar(ticker: str, from_date: str, to_date: str) -> list[dict]:
    """Return earnings announcements for ticker within ±14 days of the date range via Yahoo Finance."""

    def _fetch():
        try:
            ed = yf.Ticker(ticker).earnings_dates
            if ed is None or ed.empty:
                return []
            from_ts = pd.Timestamp(from_date) - pd.Timedelta(days=14)
            to_ts = pd.Timestamp(to_date) + pd.Timedelta(days=14)
            filtered = ed[(ed.index >= from_ts) & (ed.index <= to_ts)]
            return [
                {
                    "date": str(idx.date()),
                    "eps_estimated": row.get("EPS Estimate"),
                    "eps_actual": row.get("Reported EPS"),
                    "surprise_pct": row.get("Surprise(%)"),
                }
                for idx, row in filtered.iterrows()
            ]
        except Exception:
            return []

    return await asyncio.to_thread(_fetch)
