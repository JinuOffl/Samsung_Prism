from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any
import json
import re
import os
import requests

from customer.crew import build_customer_crew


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
    """Safely parse JSON from text, handling markdown code blocks and embedded JSON"""
    if not isinstance(text, str):
        return text
    
    text = text.strip()
    
    # Remove markdown code blocks (```json ... ``` or ``` ... ```)
    text = re.sub(r'```json\s*', '', text)
    text = re.sub(r'```\s*', '', text)
    text = text.strip()
    
    # Try direct JSON parse
    try:
        return json.loads(text)
    except Exception as e:
        print(f"  ⚠️ Direct JSON parse failed: {e}")
        pass
    
    # Try to extract JSON object from text (non-greedy match for nested objects)
    # This pattern handles nested braces better
    brace_count = 0
    start_idx = -1
    
    for i, char in enumerate(text):
        if char == '{':
            if brace_count == 0:
                start_idx = i
            brace_count += 1
        elif char == '}':
            brace_count -= 1
            if brace_count == 0 and start_idx != -1:
                try:
                    json_str = text[start_idx:i+1]
                    return json.loads(json_str)
                except:
                    start_idx = -1
    
    print(f"  ❌ All JSON parsing failed for text: {text[:300]}...")
    return None

@app.get("/")
def health():
    return {"status": "ok"}

@app.post("/run")
def run_customer(req: CustomerRequest):
    results = {}

    for competitor in req.competitors:
        print(f"\n{'='*80}")
        print(f"🔍 Processing competitor: {competitor}")
        print(f"{'='*80}\n")
        
        crew = build_customer_crew(req.company, competitor)
        crew_output = crew.kickoff()
        
        # Extract task outputs and parse them
        agents_output = {}
        final_decision = {"competitors": {}}
        
        print(f"📊 Extracting outputs from {len(crew.tasks)} tasks...\n")
        
        # Parse each task output using agent role as key
        for i, task in enumerate(crew.tasks):
            print(f"--- Task {i+1}/{len(crew.tasks)} ---")
            
            if hasattr(task, 'agent') and task.agent:
                # Get agent role/name
                agent_name = getattr(task.agent, 'role', None) or getattr(task.agent, 'role_name', None) or "Unknown"
                print(f"  🤖 Agent: {agent_name}")
                
                # Get task output - THIS IS THE KEY PART
                task_output = None
                
                # Try different ways to get the output
                if hasattr(task, 'output'):
                    task_output_obj = task.output
                    
                    # Check for raw attribute
                    if hasattr(task_output_obj, 'raw'):
                        task_output = str(task_output_obj.raw)
                        print(f"  📄 Got output from task.output.raw")
                    # Check for json_dict attribute (some versions)
                    elif hasattr(task_output_obj, 'json_dict'):
                        task_output = json.dumps(task_output_obj.json_dict)
                        print(f"  📄 Got output from task.output.json_dict")
                    # Check for pydantic attribute
                    elif hasattr(task_output_obj, 'pydantic'):
                        task_output = str(task_output_obj.pydantic)
                        print(f"  📄 Got output from task.output.pydantic")
                    # Check for content attribute
                    elif hasattr(task_output_obj, 'content'):
                        task_output = str(task_output_obj.content)
                        print(f"  📄 Got output from task.output.content")
                    # Check if it's a string directly
                    elif isinstance(task_output_obj, str):
                        task_output = task_output_obj
                        print(f"  📄 Got output from task.output (direct string)")
                    else:
                        task_output = str(task_output_obj)
                        print(f"  📄 Got output from str(task.output)")
                else:
                    task_output = str(task)
                    print(f"  📄 Got output from str(task)")
                
                if task_output:
                    print(f"  📝 Raw output (first 200 chars): {task_output[:200]}...")
                    
                    # Try to parse JSON from output
                    parsed = safe_json_parse(task_output)
                    if parsed:
                        print(f"  ✅ Successfully parsed JSON")
                        print(f"  📊 Keys: {list(parsed.keys())}")
                        agents_output[agent_name] = parsed
                    else:
                        # If parsing fails, store raw output with error flag
                        print(f"  ❌ Failed to parse JSON, storing raw output")
                        agents_output[agent_name] = {
                            "error": "Failed to parse JSON from agent output",
                            "raw": task_output[:500]  # Limit to 500 chars to avoid huge payloads
                        }
                else:
                    print(f"  ❌ No output found for this task")
                    agents_output[agent_name] = {
                        "error": "No output found for this task"
                    }
            
            print()
        
        # Build final decision summary
        print("📋 Building final decision summary...")
        sentiment_data = agents_output.get("Sentiment Analyzer", {})
        if sentiment_data and "competitors" in sentiment_data:
            comp_data = sentiment_data["competitors"].get(competitor, {})
            summary = comp_data.get("summary", "Analysis completed (no summary provided)")
        else:
            summary = "Analysis completed (partial data)"
        
        final_decision["competitors"][competitor] = {"summary": summary}
        
        # Build sources_by_card for this competitor
        sources_by_card = {
            "reviews": extract_sources(serper_raw_search(
                f"{competitor} customer reviews complaints reddit"
            )),
            "churn": extract_sources(serper_raw_search(
                f"{competitor} why customers leave switch brand"
            )),
            "features": extract_sources(serper_raw_search(
                f"{competitor} missing features product issues"
            )),
            "sentiment": extract_sources(serper_raw_search(
                f"{competitor} user satisfaction trustpilot ratings"
            )),
        }

        # Store results
        results[competitor] = {
            "final_decision": final_decision,
            "agents": agents_output,
            "sources_by_card": sources_by_card,
        }
        
        print(f"\n✅ Completed processing for {competitor}")
        print(f"📊 Agents captured: {list(agents_output.keys())}")
        print(f"{'='*80}\n")

    print(f"\n{'='*80}")
    print(f"🎉 All competitors processed: {list(results.keys())}")
    print(f"{'='*80}\n")
    
    # Print summary of what we're returning
    for comp_name, comp_data in results.items():
        print(f"\n📦 Response for {comp_name}:")
        if comp_data.get("agents"):
            for agent_name, agent_data in comp_data["agents"].items():
                has_competitors = "competitors" in agent_data
                has_error = "error" in agent_data
                print(f"  • {agent_name}: {'✅ Has data' if has_competitors else '❌ Error/Raw' if has_error else '❓ Unknown'}")
    
    return {"results": results}