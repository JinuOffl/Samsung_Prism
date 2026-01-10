from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any
import json
import re

from customer.crew import build_customer_crew

app = FastAPI(title="Customer Intelligence API", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class CustomerRequest(BaseModel):
    company: str
    competitors: List[str]

def safe_json_parse(text: str):
    """Safely parse JSON from text, handling cases where JSON is embedded in text"""
    if not isinstance(text, str):
        return text
    
    text = text.strip()
    # Try direct JSON parse
    try:
        return json.loads(text)
    except:
        pass
    
    # Try to extract JSON from text
    match = re.search(r'\{.*\}', text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except:
            pass
    
    return None

@app.get("/")
def health():
    return {"status": "ok"}

@app.post("/run")
def run_customer(req: CustomerRequest):
    results = {}

    for competitor in req.competitors:
        crew = build_customer_crew(req.company, competitor)
        crew_output = crew.kickoff()
        
        # Extract task outputs and parse them
        agents_output = {}
        final_decision = {"competitors": {}}
        
        # Parse each task output using agent role as key
        for task in crew.tasks:
            if hasattr(task, 'agent') and task.agent:
                # Get agent role/name
                agent_name = getattr(task.agent, 'role', None) or getattr(task.agent, 'role_name', None) or "Unknown"
                
                # Get task output
                if hasattr(task, 'output'):
                    task_output_obj = task.output
                    if hasattr(task_output_obj, 'raw'):
                        task_output = str(task_output_obj.raw)
                    elif hasattr(task_output_obj, 'content'):
                        task_output = str(task_output_obj.content)
                    else:
                        task_output = str(task_output_obj)
                else:
                    task_output = str(task)
                
                # Try to parse JSON from output
                parsed = safe_json_parse(task_output)
                if parsed:
                    agents_output[agent_name] = parsed
                else:
                    # If parsing fails, store raw output
                    agents_output[agent_name] = {"raw": task_output}
        
        # Build final decision summary
        sentiment_data = agents_output.get("Sentiment Analyzer", {})
        if sentiment_data and "competitors" in sentiment_data:
            comp_data = sentiment_data["competitors"].get(competitor, {})
            summary = comp_data.get("summary", "Analysis completed")
        else:
            summary = "Analysis completed"
        
        final_decision["competitors"][competitor] = {"summary": summary}
        
        results[competitor] = {
            "final_decision": final_decision,
            "agents": agents_output
        }

    return {"results": results}
