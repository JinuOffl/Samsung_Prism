"""
JSearch API via RapidAPI — real job postings.
Falls back to DYNAMIC mock data (varies per company + role) when no API key.
"""
import os
import httpx
from typing import List, Dict, Any

RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY")
RAPIDAPI_HOST = "jsearch.p.rapidapi.com"


def _dynamic_mock_jobs(query: str) -> List[Dict[str, Any]]:
    """Generate mock jobs that reflect the actual search query."""
    words = query.strip().split()
    company = words[-1] if len(words) > 1 else query
    role_hint = " ".join(words[:-1]) if len(words) > 1 else "Software Engineer"

    role_map = {
        "ai": ["AI Research Scientist", "Machine Learning Engineer", "Applied AI Engineer"],
        "cloud": ["Cloud Platform Engineer", "DevOps Architect", "Site Reliability Engineer"],
        "software": ["Senior Software Engineer", "Staff Engineer", "Principal Engineer"],
        "data": ["Data Engineer", "Data Scientist", "Analytics Engineer"],
        "product": ["Product Manager", "Director of Product", "VP of Product Strategy"],
        "chip": ["VLSI Design Engineer", "RTL Design Architect", "Chip Performance Analyst"],
        "security": ["Security Engineer", "Threat Intelligence Analyst", "Pen Tester"],
        "marketing": ["Growth Marketing Manager", "Brand Strategist", "Content Marketing Lead"],
    }

    roles = ["Senior Software Engineer", "Technical Program Manager", "Systems Architect"]
    for kw, r in role_map.items():
        if kw in query.lower():
            roles = r
            break

    locations = ["San Jose, CA", "Bengaluru, India", "Seoul, South Korea", "New York, NY"]
    posted_times = ["5 hours ago", "11 hours ago", "1 day ago", "2 days ago"]

    return [
        {
            "title": roles[i % len(roles)],
            "company": company,
            "location": locations[i % len(locations)],
            "posted": posted_times[i % len(posted_times)],
        }
        for i in range(3)
    ]


async def search_jobs(query: str) -> List[Dict[str, Any]]:
    if not RAPIDAPI_KEY:
        print(f"[JSearch] No API key — returning dynamic mock for: {query}")
        return _dynamic_mock_jobs(query)

    url = f"https://{RAPIDAPI_HOST}/search"
    headers = {
        "X-RapidAPI-Key": RAPIDAPI_KEY,
        "X-RapidAPI-Host": RAPIDAPI_HOST,
    }
    params = {"query": query, "date_posted": "week", "num_pages": "1"}

    try:
        async with httpx.AsyncClient() as client:
            r = await client.get(url, headers=headers, params=params, timeout=10.0)
            if r.status_code == 200:
                jobs = r.json().get("data", [])
                return [
                    {
                        "title": j.get("job_title"),
                        "company": j.get("employer_name"),
                        "location": f"{j.get('job_city', '')}, {j.get('job_state', '')}",
                        "posted": j.get("job_posted_at_datetime_utc", "")[:10],
                    }
                    for j in jobs[:5]
                ]
    except Exception as e:
        print(f"JSearch error: {e}")
    return _dynamic_mock_jobs(query)
