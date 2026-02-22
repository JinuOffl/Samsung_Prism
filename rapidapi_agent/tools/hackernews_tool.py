"""
HackerNews Algolia API — completely free, no key needed.
Returns latest tech discussion mentions for a company.
"""
import httpx
from typing import List, Dict, Any


async def get_hackernews_mentions(query: str) -> List[Dict[str, Any]]:
    url = "https://hn.algolia.com/api/v1/search"
    params = {
        "query": query,
        "tags": "story",
        "hitsPerPage": 5,
    }
    try:
        async with httpx.AsyncClient() as client:
            r = await client.get(url, params=params, timeout=8.0)
            if r.status_code == 200:
                hits = r.json().get("hits", [])
                return [
                    {
                        "title": h.get("title", ""),
                        "url": f"https://news.ycombinator.com/item?id={h.get('objectID')}",
                        "points": h.get("points", 0),
                        "comments": h.get("num_comments", 0),
                        "author": h.get("author", ""),
                        "posted": h.get("created_at", "")[:10],
                    }
                    for h in hits[:4]
                    if h.get("title")
                ]
    except Exception as e:
        print(f"HackerNews error: {e}")
    return []
