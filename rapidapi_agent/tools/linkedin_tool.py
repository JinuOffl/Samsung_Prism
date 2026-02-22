"""
LinkedIn Jobs Tool via RapidAPI.
Uses 'linkedin-jobs-search' on RapidAPI (free tier: 100 req/month).
Falls back to dynamic mock based on company + role when no key.
"""
import os
import httpx
from typing import List, Dict, Any

RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY")
RAPIDAPI_HOST = "linkedin-jobs-search.p.rapidapi.com"


def _dynamic_linkedin_mock(company: str, role: str) -> List[Dict[str, Any]]:
    roles = [
        "Senior Machine Learning Engineer",
        "Principal Software Engineer",
        "Product Lead — AI Platform",
        "Director of Engineering",
        "Data Science Manager",
        "VP of Technology Strategy",
    ]
    seniority = ["Senior", "Director", "Manager", "Principal", "Lead", "Staff"]
    locations = ["Bengaluru, India", "San Jose, CA", "Seoul, South Korea", "Singapore", "London, UK"]

    return [
        {
            "title": f"{seniority[i % len(seniority)]} {role or 'Engineer'}",
            "company": company,
            "location": locations[i % len(locations)],
            "seniority_level": seniority[i % len(seniority)],
            "employment_type": "Full-time",
            "posted": f"{(i + 1) * 3} days ago",
            "apply_url": f"https://www.linkedin.com/jobs/search/?keywords={company.replace(' ', '+')}",
        }
        for i in range(4)
    ]


async def get_linkedin_jobs(company: str, role: str = "") -> List[Dict[str, Any]]:
    query = f"{role} {company}".strip() if role else company

    if not RAPIDAPI_KEY:
        print(f"[LinkedIn] No API key — dynamic mock for: {query}")
        return _dynamic_linkedin_mock(company, role)

    headers = {
        "X-RapidAPI-Key": RAPIDAPI_KEY,
        "X-RapidAPI-Host": RAPIDAPI_HOST,
    }
    params = {
        "keywords": query,
        "locationId": "",
        "datePosted": "anyTime",
        "sort": "mostRelevant",
    }

    try:
        async with httpx.AsyncClient() as client:
            r = await client.get(
                f"https://{RAPIDAPI_HOST}/",
                headers=headers,
                params=params,
                timeout=10.0,
            )
            if r.status_code == 200:
                jobs = r.json() if isinstance(r.json(), list) else r.json().get("data", [])
                return [
                    {
                        "title": j.get("title", ""),
                        "company": j.get("company", company),
                        "location": j.get("location", ""),
                        "seniority_level": j.get("seniority_level", ""),
                        "employment_type": j.get("employment_type", "Full-time"),
                        "posted": j.get("ago", ""),
                        "apply_url": j.get("url", ""),
                    }
                    for j in jobs[:5]
                ]
    except Exception as e:
        print(f"[LinkedIn] API error: {e}")

    return _dynamic_linkedin_mock(company, role)
