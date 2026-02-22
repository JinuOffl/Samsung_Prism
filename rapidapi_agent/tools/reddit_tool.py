"""
Reddit JSON API — completely free, no key needed.
Returns latest Reddit posts/discussions about a topic.
"""
import httpx
from typing import List, Dict, Any


async def get_reddit_posts(query: str, subreddit: str = "") -> List[Dict[str, Any]]:
    headers = {"User-Agent": "MarketPulse/1.0 (research bot)"}

    if subreddit:
        url = f"https://www.reddit.com/r/{subreddit}/search.json"
        params = {"q": query, "sort": "new", "limit": 5, "restrict_sr": "true"}
    else:
        url = "https://www.reddit.com/search.json"
        params = {"q": query, "sort": "new", "limit": 5}

    try:
        async with httpx.AsyncClient() as client:
            r = await client.get(url, params=params, headers=headers, timeout=8.0)
            if r.status_code == 200:
                children = r.json().get("data", {}).get("children", [])
                posts = []
                for c in children:
                    d = c.get("data", {})
                    if d.get("title"):
                        posts.append({
                            "title": d["title"],
                            "subreddit": d.get("subreddit", ""),
                            "score": d.get("score", 0),
                            "comments": d.get("num_comments", 0),
                            "url": f"https://reddit.com{d.get('permalink', '')}",
                            "posted": d.get("created_utc", 0),
                        })
                return posts
    except Exception as e:
        print(f"Reddit error: {e}")
    return []
