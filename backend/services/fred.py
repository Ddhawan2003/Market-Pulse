import os
from datetime import date, timedelta
import httpx

_BASE = "https://api.stlouisfed.org/fred"


def _key() -> str:
    return os.environ["FRED_API_KEY"]


async def _fetch_observation(series_id: str, obs_date: str) -> float | None:
    """Fetch a single FRED observation, walking back up to 5 days to skip holidays."""
    d = date.fromisoformat(obs_date)
    async with httpx.AsyncClient(timeout=10) as client:
        for _ in range(5):
            r = await client.get(
                f"{_BASE}/series/observations",
                params={
                    "series_id": series_id,
                    "observation_start": d.isoformat(),
                    "observation_end": d.isoformat(),
                    "api_key": _key(),
                    "file_type": "json",
                },
            )
            r.raise_for_status()
            obs = r.json().get("observations", [])
            if obs and obs[0]["value"] != ".":
                return float(obs[0]["value"])
            d -= timedelta(days=1)
    return None


async def fetch_treasury_yield(trade_date: str) -> float | None:
    """Return 10-year treasury yield (%) for trade_date."""
    return await _fetch_observation("DGS10", trade_date)


async def fetch_vix(trade_date: str) -> float | None:
    """Return VIX closing level for trade_date."""
    return await _fetch_observation("VIXCLS", trade_date)
