from dotenv import load_dotenv
load_dotenv()
import json
from fastapi.middleware.cors import CORSMiddleware

from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Dict
from twin.crew import build_twin_crew
import concurrent.futures
from typing import Any, Dict, List
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI(title="Digital Twin API", version="1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],   # React
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class TwinRequest(BaseModel):
    companies: List[str]

class AgentResults(BaseModel):
    final_decision: Dict[str, Any]
    agents: Dict[str, Dict[str, Any]]
    sources_by_card: Dict[str, List[Dict[str, str]]] = {}

class TwinResponse(BaseModel):
    results: Dict[str, AgentResults]

@app.get("/")
def health():
    return {"status": "Digital Twin API running"}

# ---- Run one company ----
def safe_json(raw):
    try:
        # extract JSON even if model added text before it
        start = raw.find("{")
        end = raw.rfind("}") + 1
        return json.loads(raw[start:end])
    except:
        return {"summary": raw, "data": None}


def run_company(company):
    crew, sources_by_card = build_twin_crew(company)
    output = crew.kickoff()

    agent_outputs = {}

    if hasattr(output, "tasks_output"):
        for task in output.tasks_output:
            raw = task.raw
            agent_outputs[task.agent] = safe_json(raw)

    final = safe_json(output.raw)

    return company, {
        "final_decision": final,
        "agents": agent_outputs,
        "sources_by_card": sources_by_card,
    }

@app.post("/run", response_model=TwinResponse)
def run_twin(req: TwinRequest):
    results = {}

    with concurrent.futures.ThreadPoolExecutor() as executor:
        futures = [executor.submit(run_company, c) for c in req.companies]

        for future in concurrent.futures.as_completed(futures):
            company, output = future.result()
            results[company] = output

    return {"results": results}
