"""
Google Trends via pytrends — completely free, no API key needed.
Returns interest-over-time score and direction for a company/topic.
"""
from typing import Dict, Any


def get_google_trends(keyword: str) -> Dict[str, Any]:
    """
    Synchronous — call with asyncio.to_thread() from async code.
    Returns trend score (0–100), direction, and a label string.
    """
    try:
        from pytrends.request import TrendReq
        pytrends = TrendReq(hl="en-US", tz=330)  # IST offset
        pytrends.build_payload([keyword], cat=0, timeframe="now 7-d", geo="", gprop="")
        data = pytrends.interest_over_time()

        if not data.empty and keyword in data.columns:
            series = data[keyword].dropna()
            if len(series) >= 2:
                latest = int(series.iloc[-1])
                avg = int(series.mean())
                direction = (
                    "Rising 🔺" if latest > avg * 1.1 else
                    "Falling 🔻" if latest < avg * 0.9 else
                    "Stable ➡️"
                )
                return {
                    "score": latest,
                    "avg": avg,
                    "direction": direction,
                    "label": f"Interest {latest}/100 (7-day avg: {avg})",
                }
    except Exception as e:
        print(f"[Trends] Error for '{keyword}': {e}")

    return {
        "score": 0,
        "avg": 0,
        "direction": "Unavailable",
        "label": "Trend data temporarily unavailable",
    }
