from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from backend.schemas import WarSimulationRequest
from war_simulation_agent.orchestrator import get_orchestrator
import uvicorn
import os
import json
import re
import requests
from typing import List, Dict

from dotenv import load_dotenv
load_dotenv()


# -------------------------
# Serper helper (raw HTTP – for source links only)
# -------------------------
def serper_raw_search(query: str, num: int = 5) -> dict:
    api_key = os.getenv("SERPER_API_KEY")
    if not api_key:
        return {}
    try:
        resp = requests.post(
            "https://google.serper.dev/search",
            headers={"X-API-KEY": api_key, "Content-Type": "application/json"},
            json={"q": query, "num": num},
            timeout=15,
        )
        return resp.json()
    except Exception:
        return {}


def extract_sources(serper_resp: dict) -> List[Dict[str, str]]:
    sources = []
    organic = serper_resp.get("organic") or serper_resp.get("results") or []
    for item in organic:
        url = item.get("link") or item.get("url") or ""
        if url:
            sources.append({
                "title": (item.get("title") or "Source")[:80],
                "url": url,
            })
    return sources

# -----------------------------
# FastAPI App Initialization
# -----------------------------
app = FastAPI(
    title="One Last Time War Simulation API",
    description="Backend API for CrewAI-based War Simulation",
    version="1.0.0"
)

# -----------------------------
# CORS
# -----------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------
# Utility: Safe JSON Parser
# -----------------------------
def safe_json_parse(text: str):
    if not isinstance(text, str):
        return text

    text = text.strip()
    try:
        return json.loads(text)
    except Exception:
        pass

    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except Exception:
            pass

    return text


# -----------------------------
# Main API Endpoint
# -----------------------------
@app.post("/run")
def run_war_simulation(payload: WarSimulationRequest):
    """
    Run war simulation analysis for a company against competitors.
    API key is loaded from .env file automatically.
    """
    if not payload.our_company or not payload.competitors:
        raise HTTPException(status_code=400, detail="Missing inputs: our_company and competitors are required")

    # 🔐 Get API key from environment
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise HTTPException(
            status_code=500, 
            detail="GROQ_API_KEY not found in .env file. Please add it to continue."
        )

    try:
        orchestrator = get_orchestrator(verbose=False)

        result = orchestrator.run(
            competitive_scenario=f"{payload.our_company} competitor analysis",
            competitors=payload.competitors,
            market_segment=payload.market_segment or "Technology",
            company=payload.our_company
        )

        final_output = safe_json_parse(
            str(result.raw) if hasattr(result, "raw") else str(result)
        )

        agent_outputs = {}
        if hasattr(result, "tasks_output"):
            for task in result.tasks_output:
                agent_outputs[str(task.agent)] = safe_json_parse(
                    str(task.raw) if hasattr(task, "raw") else str(task.output)
                )

        # Build per-card sources from targeted searches
        company = payload.our_company
        competitors_str = ", ".join(payload.competitors)
        sources_by_card = {
            "pricing_war": extract_sources(serper_raw_search(
                f"{company} vs {competitors_str} price war strategy response"
            )),
            "product_strategy": extract_sources(serper_raw_search(
                f"{company} product strategy roadmap market positioning"
            )),
            "go_to_market": extract_sources(serper_raw_search(
                f"{company} go to market strategy marketing execution"
            )),
            "market_response": extract_sources(serper_raw_search(
                f"{company} market share competitive response {competitors_str}"
            )),
        }

        return {
            "status": "success",
            "company": payload.our_company,
            "competitors": payload.competitors,
            "final_output": final_output,
            "agent_outputs": agent_outputs,
            "sources_by_card": sources_by_card,
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error running war simulation: {str(e)}"
        )


# -----------------------------
# Health Check Endpoint
# -----------------------------
@app.get("/")
def health_check():
    return {
        "status": "online",
        "service": "One Last Time War Simulation API",
        "version": "1.0.0"
    }


# -----------------------------
# Local Dev Runner
# -----------------------------
if __name__ == "__main__":
    uvicorn.run(
        "backend.app:app",
        host="127.0.0.1",
        port=8003,
        reload=True
    )
