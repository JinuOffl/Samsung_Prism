"""
Wikipedia REST API — completely free, no key needed.
Returns company/topic summary and page metadata.
"""
import httpx
from typing import Dict, Any


async def get_wikipedia_summary(topic: str) -> Dict[str, Any]:
    # Clean the topic to a URL-safe title
    title = topic.strip().replace(" ", "_")
    url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{title}"
    try:
        async with httpx.AsyncClient() as client:
            r = await client.get(url, timeout=8.0)
            if r.status_code == 200:
                d = r.json()
                return {
                    "extract": d.get("extract", "")[:400],
                    "title": d.get("title", topic),
                    "description": d.get("description", ""),
                    "page_url": d.get("content_urls", {}).get("desktop", {}).get("page", ""),
                }
    except Exception as e:
        print(f"Wikipedia error: {e}")
    return {}
