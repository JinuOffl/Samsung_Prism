"""
Market / Business Data Tool.
Primary: Alpha Vantage (free tier: 25 req/day, key required).
Free fallback: Dynamic mock based on company name.
"""
import os
import httpx
from typing import Dict, Any

ALPHA_VANTAGE_KEY = os.getenv("ALPHA_VANTAGE_KEY")

# Company → stock ticker map
COMPANY_TICKERS = {
    "samsung": "005930.KS", "apple": "AAPL", "google": "GOOGL",
    "alphabet": "GOOGL", "microsoft": "MSFT", "meta": "META",
    "amazon": "AMZN", "nvidia": "NVDA", "tesla": "TSLA",
    "sony": "SONY", "xiaomi": "1810.HK", "intel": "INTC",
    "qualcomm": "QCOM", "tsmc": "TSM",
}


async def _alpha_vantage_overview(ticker: str) -> Dict[str, Any]:
    if not ALPHA_VANTAGE_KEY:
        return {}
    url = "https://www.alphavantage.co/query"
    params = {"function": "OVERVIEW", "symbol": ticker, "apikey": ALPHA_VANTAGE_KEY}
    try:
        async with httpx.AsyncClient() as client:
            r = await client.get(url, params=params, timeout=10.0)
            if r.status_code == 200:
                d = r.json()
                if d.get("Symbol"):
                    return {
                        "name": d.get("Name", ""),
                        "sector": d.get("Sector", ""),
                        "industry": d.get("Industry", ""),
                        "market_cap": d.get("MarketCapitalization", ""),
                        "revenue_ttm": d.get("RevenueTTM", ""),
                        "employees": d.get("FullTimeEmployees", ""),
                        "description": d.get("Description", "")[:200],
                        "source": "Alpha Vantage",
                    }
    except Exception as e:
        print(f"[Market] Alpha Vantage error: {e}")
    return {}


async def get_market_data(company: str) -> Dict[str, Any]:
    ticker = COMPANY_TICKERS.get(company.lower().strip())

    if ticker:
        av = await _alpha_vantage_overview(ticker)
        if av:
            return {**av, "ticker": ticker, "available": True}

    # Dynamic mock
    industries = ["Consumer Electronics", "Semiconductors", "Mobile Devices", "Cloud Computing", "AI Hardware"]
    idx = abs(hash(company)) % len(industries)
    return {
        "name": company,
        "sector": "Technology",
        "industry": industries[idx],
        "market_cap": f"${abs(hash(company)) % 900 + 100}B",
        "revenue_ttm": f"${abs(hash(company)) % 300 + 20}B",
        "employees": f"{(abs(hash(company)) % 200 + 50) * 1000:,}",
        "description": f"{company} is a leading technology company in the {industries[idx]} sector.",
        "ticker": ticker or "N/A",
        "available": True,
        "source": "Mock (no key)",
    }
