import os
import requests

SERPER_API_KEY = os.getenv("SERPER_API_KEY")

def search(query: str, **kwargs) -> str:
    """
    Serper search tool compatible with CrewAI
    Accepts extra kwargs like max_results, search_depth, etc.
    """
    if not SERPER_API_KEY:
        return "SERPER_API_KEY not set"

    url = "https://google.serper.dev/search"

    headers = {
        "X-API-KEY": SERPER_API_KEY,
        "Content-Type": "application/json"
    }

    payload = {
        "q": query,
        "num": kwargs.get("max_results", 5)  # CrewAI safe default
    }

    try:
        response = requests.post(
            url,
            headers=headers,
            json=payload,
            timeout=30
        )
        response.raise_for_status()
        data = response.json()

        results = []
        for item in data.get("organic", []):
            title = item.get("title", "")
            snippet = item.get("snippet", "")
            results.append(f"{title}: {snippet}")

        return "\n".join(results) if results else "No search results found."

    except Exception as e:
        return f"Search error: {str(e)}"
