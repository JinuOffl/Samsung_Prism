from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from backend.schemas import WarSimulationRequest
from war_simulation_agent.orchestrator import get_orchestrator
import uvicorn
import os
import json
import re

from dotenv import load_dotenv
load_dotenv()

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

        return {
            "status": "success",
            "company": payload.our_company,
            "competitors": payload.competitors,
            "final_output": final_output,
            "agent_outputs": agent_outputs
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
