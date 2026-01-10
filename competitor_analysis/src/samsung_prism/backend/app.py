from dotenv import load_dotenv
import os
import json

load_dotenv()

print("GROQ_API_KEY loaded:", bool(os.getenv("GROQ_API_KEY")))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from samsung_prism.crew import SamsungCompetitorIntelligenceCrew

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

        return IntelligenceResponse(
            agent_outputs=agent_outputs,
            final_output=final_output_str
        )

    except Exception as e:
        print(f"❌ Error during analysis: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )