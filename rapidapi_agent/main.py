from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import uvicorn
import os
from dotenv import load_dotenv
from enrich import enrich_context

load_dotenv()

app = FastAPI(title="RapidAPI Enrichment Agent")

# Enable CORS for all crew frontends
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class EnrichRequest(BaseModel):
    card_type: str
    company: str
    context_text: str
    competitor: Optional[str] = None

@app.get("/health")
async def health():
    return {"status": "healthy", "rapidapi_key_set": bool(os.getenv("RAPIDAPI_KEY"))}

@app.post("/enrich")
async def enrich(request: EnrichRequest):
    try:
        result = await enrich_context(
            request.card_type, 
            request.company, 
            request.context_text, 
            request.competitor
        )
        return result
    except Exception as e:
        print(f"Enrichment error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8010)
