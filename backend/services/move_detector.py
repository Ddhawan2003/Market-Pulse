from db import get_db


def detect_moves(ticker: str, threshold: float = 2.0) -> list[dict]:
    """Scan ticker_history for close-to-close moves exceeding threshold %.

    Returns a list of dicts with keys: ticker, date, price_change_pct.
    """
    db = get_db()
    rows = (
        db.table("ticker_history")
        .select("ticker, date, close")
        .eq("ticker", ticker)
        .order("date", desc=False)
        .execute()
        .data
    )

    moves = []
    for i in range(1, len(rows)):
        prev_close = float(rows[i - 1]["close"])
        curr_close = float(rows[i]["close"])
        if prev_close == 0:
            continue
        pct = (curr_close - prev_close) / prev_close * 100
        if abs(pct) >= threshold:
            moves.append({
                "ticker": ticker,
                "date": rows[i]["date"],
                "price_change_pct": round(pct, 4),
            })

    return moves
