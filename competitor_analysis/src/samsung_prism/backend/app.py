from dotenv import load_dotenv
import os
import json
import requests

load_dotenv()

print("GROQ_API_KEY loaded:", bool(os.getenv("GROQ_API_KEY")))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from samsung_prism.crew import SamsungCompetitorIntelligenceCrew
from typing import List, Dict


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


app = FastAPI(
    title="Samsung PRISM – Competitor Intelligence API",
    version="1.1.0"
)

# 🔥 ADD CORS MIDDLEWARE
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------
# Schemas
# -----------------------------
class IntelligenceRequest(BaseModel):
    our_company: str
    competitors: list[str]


class IntelligenceResponse(BaseModel):
    agent_outputs: dict
    final_output: str
    sources_by_card: dict = {}


# -----------------------------
# Health Check
# -----------------------------
@app.get("/")
def health_check():
    return {"status": "✅ Samsung PRISM API running"}


# -----------------------------
# Run Intelligence Analysis
# -----------------------------
@app.post("/analyze", response_model=IntelligenceResponse)
def analyze(payload: IntelligenceRequest):
    if not payload.our_company or not payload.competitors:
        raise HTTPException(
            status_code=400,
            detail="our_company and competitors are required"
        )

    try:
        crew_instance = SamsungCompetitorIntelligenceCrew()
        crew = crew_instance.crew()

        # Kickoff
        final_result = crew.kickoff(
            inputs={
                "our_company": payload.our_company,
                "competitors": payload.competitors
            }
        )

        # 🔥 COLLECT ALL TASK OUTPUTS
        agent_outputs = {}

        for task in crew.tasks:
            agent_name = task.agent.role
            agent_outputs[agent_name] = str(task.output)

        # 🔍 DEBUG: Print the final_result to understand its structure
        print("=" * 50)
        print("Final Result Type:", type(final_result))
        print("Final Result:", final_result)
        print("=" * 50)
        
        # Convert final_result to string
        final_output_str = str(final_result)
        
        # Try to validate it's proper JSON
        try:
            json.loads(final_output_str)
            print("✅ final_output is valid JSON")
        except json.JSONDecodeError as e:
            print(f"⚠️ final_output is NOT valid JSON: {e}")
            print("Attempting to extract JSON...")
            
            # Try to find JSON content in the string
            import re
            json_match = re.search(r'\{[\s\S]*\}', final_output_str)
            if json_match:
                final_output_str = json_match.group(0)
                print("✅ Extracted JSON from result")
            else:
                print("❌ Could not extract valid JSON")

        # Build per-card sources from targeted searches
        competitor_list = ", ".join(payload.competitors)
        sources_by_card = {
            "web_recon": extract_sources(serper_raw_search(
                f"{competitor_list} website news announcements"
            )),
            "social": extract_sources(serper_raw_search(
                f"{competitor_list} social media marketing campaigns"
            )),
            "hiring": extract_sources(serper_raw_search(
                f"{competitor_list} job openings hiring talent"
            )),
            "patents": extract_sources(serper_raw_search(
                f"{competitor_list} patents research development"
            )),
            "pricing": extract_sources(serper_raw_search(
                f"{competitor_list} pricing strategy market price"
            )),
            "synthesis": extract_sources(serper_raw_search(
                f"{payload.our_company} vs {competitor_list} competitive analysis"
            )),
        }

        return IntelligenceResponse(
            agent_outputs=agent_outputs,
            final_output=final_output_str,
            sources_by_card=sources_by_card,
        )

    except Exception as e:
        print(f"❌ Error during analysis: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )