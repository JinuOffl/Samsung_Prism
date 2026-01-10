from dotenv import load_dotenv
load_dotenv()  # 🔥 MUST be first

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import os
import time
import json

from new_crew.crew import OrganizationFeedbackCrew

# -------------------------
# App
# -------------------------
app = FastAPI(
    title="Organization Feedback Intelligence API",
    description="Analyzes real user & industry feedback using CrewAI + Serper",
    version="1.0.0"
)

# -------------------------
# CORS
# -------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------------
# Models
# -------------------------
class FeedbackRequest(BaseModel):
    company_name: str


class TaskOutput(BaseModel):
    task_name: str
    task_id: Optional[str] = None
    status: str
    output: str
    agent: str


class FeedbackResponse(BaseModel):
    company_name: str
    tasks: List[TaskOutput]
    final_result: Dict[str, Any]


# -------------------------
# Health
# -------------------------
@app.get("/")
def health_check():
    return {"status": "ok", "message": "Feedback Intelligence API is running"}


# -------------------------
# Main Endpoint
# -------------------------
@app.post("/analyze", response_model=FeedbackResponse)
def analyze_feedback(payload: FeedbackRequest):
    company_name = payload.company_name.strip()

    if not company_name:
        raise HTTPException(status_code=400, detail="company_name cannot be empty")

    # ENV validation
    if not os.getenv("GROQ_API_KEY"):
        raise HTTPException(
            status_code=500,
            detail="GROQ_API_KEY not found. Check your .env file."
        )

    # -------------------------
    # Initialize crew (IMPORTANT FIX)
    # -------------------------
    crew_instance = OrganizationFeedbackCrew()

    try:
        crew_instance.kickoff_with_retry(
            inputs={"company_name": company_name},
            max_retries=3
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    crew = crew_instance.crew()

    # -------------------------
    # Task mapping
    # -------------------------
    task_mappings = [
        ("collect_user_feedback", "User Feedback Intelligence Analyst"),
        ("analyze_industry_feedback", "Industry & Market Perception Analyst"),
        ("synthesize_final_insights", "Strategic Insight Synthesizer")
    ]

    task_outputs: List[TaskOutput] = []
    final_result: Dict[str, Any] | None = None

    # -------------------------
    # Extract task outputs
    # -------------------------
    for idx, task in enumerate(crew.tasks):
        task_name, agent_name = task_mappings[idx]

        output_text = "No output available"
        if hasattr(task, "output") and task.output:
            if hasattr(task.output, "raw"):
                output_text = str(task.output.raw)
            elif hasattr(task.output, "content"):
                output_text = str(task.output.content)
            else:
                output_text = str(task.output)

        task_outputs.append(TaskOutput(
            task_name=task_name,
            task_id=str(task.id) if hasattr(task, "id") else None,
            status=getattr(task, "status", "completed"),
            output=output_text,
            agent=agent_name
        ))

        # ✅ Parse final_result ONLY from synthesize task
        if task_name == "synthesize_final_insights":
            try:
                final_result = json.loads(output_text)
            except json.JSONDecodeError:
                raise HTTPException(
                    status_code=500,
                    detail="Final synthesis output is not valid JSON"
                )

    # -------------------------
    # Hard safety checks
    # -------------------------
    if final_result is None:
        raise HTTPException(
            status_code=500,
            detail="Final synthesis task did not produce output"
        )

    if final_result.get("company") != company_name:
        raise HTTPException(
            status_code=500,
            detail="Company name mismatch detected in synthesis output"
        )

    # -------------------------
    # Return response
    # -------------------------
    return FeedbackResponse(
        company_name=company_name,
        tasks=task_outputs,
        final_result=final_result
    )
