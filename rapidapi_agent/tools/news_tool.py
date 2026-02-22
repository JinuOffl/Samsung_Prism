"""
Real-Time News Data via RapidAPI.
Falls back to DuckDuckGo Instant Answers + Hacker News when no key.
"""
import os
import httpx
from typing import List, Dict, Any

RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY")
RAPIDAPI_HOST = "real-time-news-data.p.rapidapi.com"


async def _duckduckgo_fallback(query: str) -> List[Dict[str, Any]]:
    """DuckDuckGo Instant Answer API — no key required."""
    try:
        async with httpx.AsyncClient() as client:
            r = await client.get(
                "https://api.duckduckgo.com/",
                params={"q": query, "format": "json", "no_redirect": "1", "no_html": "1"},
                timeout=8.0,
                follow_redirects=True,
            )
            if r.status_code == 200:
                data = r.json()
                results = []

                # RelatedTopics from DDG
                for topic in data.get("RelatedTopics", [])[:4]:
                    text = topic.get("Text") or topic.get("Name", "")
                    url = topic.get("FirstURL", "#")
                    if text and len(text) > 10:
                        results.append({
                            "headline": text[:120],
                            "source": "DuckDuckGo",
                            "url": url,
                            "posted": "recent",
                        })

                # Abstract as first item if available
                abstract = data.get("AbstractText", "")
                if abstract:
                    results.insert(0, {
                        "headline": abstract[:120],
                        "source": data.get("AbstractSource", "Wikipedia"),
                        "url": data.get("AbstractURL", "#"),
                        "posted": "latest",
                    })
                return results[:3]
    except Exception as e:
        print(f"DuckDuckGo error: {e}")
    return []


async def get_latest_news(query: str) -> List[Dict[str, Any]]:
    if not RAPIDAPI_KEY:
        print(f"[News] No API key — using DuckDuckGo fallback for: {query}")
        return await _duckduckgo_fallback(query)

    url = f"https://{RAPIDAPI_HOST}/search"
    headers = {
        "X-RapidAPI-Key": RAPIDAPI_KEY,
        "X-RapidAPI-Host": RAPIDAPI_HOST,
    }
    params = {"query": query, "limit": "5"}

    try:
        async with httpx.AsyncClient() as client:
            r = await client.get(url, headers=headers, params=params, timeout=10.0)
            if r.status_code == 200:
                news = r.json().get("data", [])
                return [
                    {
                        "headline": n.get("title"),
                        "source": n.get("source"),
                        "url": n.get("link"),
                        "posted": n.get("published_at", "")[:16],
                    }
                    for n in news[:3]
                ]
    except Exception as e:
        print(f"News API error: {e}")

    # Fallback even if key is set but request failed
    return await _duckduckgo_fallback(query)
