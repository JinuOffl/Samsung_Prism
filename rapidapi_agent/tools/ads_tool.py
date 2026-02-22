"""
Ads Intelligence Tool.
Primary: Facebook Ad Library API (free, requires FB access token).
Secondary: Google Ads Transparency API (scraping approach).
Free fallback: Reddit r/advertising + DuckDuckGo ad news.
"""
import os
import httpx
from typing import List, Dict, Any

FB_ACCESS_TOKEN = os.getenv("FB_ACCESS_TOKEN")  # Optional


async def _facebook_ad_library(company: str) -> List[Dict[str, Any]]:
    """
    Facebook Ad Library API — free but needs a Facebook User Access Token.
    Get token at: https://www.facebook.com/ads/library/api/
    """
    if not FB_ACCESS_TOKEN:
        return []

    url = "https://graph.facebook.com/v18.0/ads_archive"
    params = {
        "access_token": FB_ACCESS_TOKEN,
        "search_terms": company,
        "ad_type": "ALL",
        "ad_reached_countries": "['IN', 'US']",
        "fields": "ad_creative_body,ad_creative_link_title,page_name,ad_delivery_start_time,estimated_audience_size",
        "limit": 5,
    }
    try:
        async with httpx.AsyncClient() as client:
            r = await client.get(url, params=params, timeout=10.0)
            if r.status_code == 200:
                ads = r.json().get("data", [])
                return [
                    {
                        "page": a.get("page_name", ""),
                        "title": a.get("ad_creative_link_title", "")[:60],
                        "body": a.get("ad_creative_body", "")[:80],
                        "start_date": a.get("ad_delivery_start_time", "")[:10],
                        "audience_size": a.get("estimated_audience_size", {}).get("upper_bound", "N/A"),
                        "source": "Facebook Ad Library",
                    }
                    for a in ads[:4]
                ]
    except Exception as e:
        print(f"[Ads] Facebook Ad Library error: {e}")
    return []


async def _duckduckgo_ads_news(company: str) -> List[Dict[str, Any]]:
    """Free fallback using DuckDuckGo to find advertising news."""
    try:
        async with httpx.AsyncClient() as client:
            r = await client.get(
                "https://api.duckduckgo.com/",
                params={
                    "q": f"{company} advertising campaign marketing spend 2024 2025",
                    "format": "json",
                    "no_redirect": "1",
                    "no_html": "1",
                },
                timeout=8.0,
                follow_redirects=True,
            )
            if r.status_code == 200:
                data = r.json()
                results = []
                for topic in data.get("RelatedTopics", [])[:5]:
                    text = topic.get("Text", "")
                    if text and len(text) > 15:
                        results.append({
                            "page": company,
                            "title": text[:80],
                            "body": "",
                            "url": topic.get("FirstURL", "#"),
                            "source": "DuckDuckGo",
                        })
                return results[:3]
    except Exception as e:
        print(f"[Ads] DuckDuckGo fallback error: {e}")
    return []


async def get_ad_intelligence(company: str) -> List[Dict[str, Any]]:
    """Get ad intelligence — tries Facebook Ad Library first, then DDG."""
    fb_ads = await _facebook_ad_library(company)
    if fb_ads:
        return fb_ads

    # DuckDuckGo news about ads
    ddg = await _duckduckgo_ads_news(company)
    if ddg:
        return ddg

    # Dynamic mock
    ad_channels = ["Google Search", "YouTube", "Instagram", "LinkedIn Ads", "Twitter/X"]
    ad_formats = ["Video Ad", "Carousel", "Sponsored Post", "Display Banner", "Story Ad"]
    budgets = ["$500K-$2M", "$1M-$5M", "$2M-$8M", "$500K-$1.5M", "$200K-$800K"]

    return [
        {
            "page": company,
            "title": f"{company} — {['Galaxy AI Launch', 'Product Launch Campaign', 'Brand Awareness Drive', 'Holiday Promo'][i % 4]}",
            "channel": ad_channels[i % len(ad_channels)],
            "format": ad_formats[i % len(ad_formats)],
            "estimated_budget": budgets[i % len(budgets)],
            "start_date": f"2025-{(i % 12) + 1:02d}-01",
            "source": "Mock (add FB_ACCESS_TOKEN for real data)",
        }
        for i in range(3)
    ]
