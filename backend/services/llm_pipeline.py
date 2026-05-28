import json
import os
import openai

_client: openai.OpenAI | None = None

_SYSTEM_PROMPT = (
    "You are a financial analyst. Given data about a significant stock move, "
    "identify and rank the primary causal factors. Be concise and evidence-based."
)

_USER_TEMPLATE = """\
A stock moved significantly. Analyze the context below and return a JSON array of causes.

Context:
{context}

Each cause object must have:
- rank (integer, 1 = primary)
- category (one of: MACRO, SECTOR, COMPANY_SPECIFIC, SYMPATHY, NARRATIVE)
- confidence (float 0-1)
- attribution_pct (float 0-100; all ranks must sum to ~100)
- headline (one sentence)
- evidence (array of strings)

Respond with only the JSON array, no other text."""


def _get_client() -> openai.OpenAI:
    global _client
    if _client is None:
        _client = openai.OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=os.environ["OPENROUTER_API_KEY"],
        )
    return _client


def build_context(
    ticker: str,
    date: str,
    move_pct: float,
    spy_pct: float | None,
    sector_pct: float | None,
    yield_delta_bps: float | None,
    vix_level: float | None,
    news: list[dict],
    earnings: list[dict],
) -> dict:
    """Assemble the context blob that will be sent to the LLM."""
    return {
        "ticker": ticker,
        "date": date,
        "price_change_pct": move_pct,
        "spy_change_pct": spy_pct,
        "sector_change_pct": sector_pct,
        "yield_delta_bps": yield_delta_bps,
        "vix_level": vix_level,
        "news": news,
        "earnings_nearby": earnings,
    }


def run_attribution(context: dict) -> list[dict]:
    """Call GPT-4o to attribute the cause of a stock move.

    Returns a list of cause dicts ranked by primary attribution.
    """
    client = _get_client()

    response = client.chat.completions.create(
        model="openai/gpt-4o",
        max_tokens=1024,
        messages=[
            {"role": "system", "content": _SYSTEM_PROMPT},
            {
                "role": "user",
                "content": _USER_TEMPLATE.format(context=json.dumps(context, indent=2)),
            },
        ],
    )

    raw = response.choices[0].message.content.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()
    return json.loads(raw)
