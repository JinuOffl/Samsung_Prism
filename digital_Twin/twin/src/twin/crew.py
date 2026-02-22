import os
import yaml
from crewai import Crew, Agent, Task, LLM
from twin.tools.serper_tool import search

# -------------------------
# Paths & Config
# -------------------------
BASE_DIR = os.path.dirname(__file__)
CONFIG_DIR = os.path.join(BASE_DIR, "config")

with open(os.path.join(CONFIG_DIR, "agents.yaml")) as f:
    agent_cfg = yaml.safe_load(f)

with open(os.path.join(CONFIG_DIR, "tasks.yaml")) as f:
    task_cfg = yaml.safe_load(f)

# -------------------------
# LLM Factory (CRITICAL)
# -------------------------
def get_llm():
    api_key = os.getenv("GROQ_API_KEY")
    model = os.getenv("GROQ_MODEL_NAME")
    base_url = os.getenv("GROQ_API_BASE")

    if not api_key:
        raise RuntimeError("GROQ_API_KEY is missing")
    if not model:
        raise RuntimeError("GROQ_MODEL_NAME is missing")

    return LLM(
        api_key=api_key,
        model=model,
        base_url=base_url
    )

# -------------------------
# Source extraction (used by API)
# -------------------------
def extract_sources(serper_response: dict):
    """Extract title+url from Serper organic results."""
    sources = []
    organic = serper_response.get("organic") or serper_response.get("results") or []
    for item in organic:
        url = item.get("link") or item.get("url") or ""
        if url:
            sources.append({
                "title": (item.get("title") or item.get("title_raw") or "Source")[:80],
                "url": url,
            })
    return sources


# -------------------------
# Crew Builder
# -------------------------
def build_twin_crew(company: str):
    """
    Build Digital Twin crew with topic-specific Serper searches per task.
    Returns (crew, sources_by_card) so each card gets its relevant sources.
    """
    llm = get_llm()

    agents = {
        name: Agent(**cfg, llm=llm)
        for name, cfg in agent_cfg.items()
    }

    # Topic-specific searches so each card has relevant sources
    behavior_resp = search(f"{company} strategic behavior patterns business strategy")
    roadmap_resp = search(f"{company} product roadmap launch 2025 leaks")
    pricing_resp = search(f"{company} pricing strategy discount price")
    launch_resp = search(f"{company} product launch timeline rumors 2025")
    executive_resp = search(f"{company} market position competitive strategy overview 2025")

    sources_by_card = {
        "behavior": extract_sources(behavior_resp),
        "roadmap": extract_sources(roadmap_resp),
        "pricing": extract_sources(pricing_resp),
        "launch": extract_sources(launch_resp),
        "executive": extract_sources(executive_resp),
    }

    tasks = [
        Task(
            description=task_cfg["behavior_task"]["description"].format(company=company)
            + f"\n\nLive market intelligence for {company}:\n{behavior_resp}",
            expected_output=task_cfg["behavior_task"]["expected_output"],
            agent=agents["behavior_modeler"],
        ),
        Task(
            description=task_cfg["roadmap_task"]["description"].format(company=company)
            + f"\n\nLive market intelligence for {company}:\n{roadmap_resp}",
            expected_output=task_cfg["roadmap_task"]["expected_output"],
            agent=agents["roadmap_predictor"],
        ),
        Task(
            description=task_cfg["pricing_task"]["description"].format(company=company)
            + f"\n\nLive market intelligence for {company}:\n{pricing_resp}",
            expected_output=task_cfg["pricing_task"]["expected_output"],
            agent=agents["pricing_predictor"],
        ),
        Task(
            description=task_cfg["launch_task"]["description"].format(company=company)
            + f"\n\nLive market intelligence for {company}:\n{launch_resp}",
            expected_output=task_cfg["launch_task"]["expected_output"],
            agent=agents["launch_engine"],
        ),
    ]

    crew = Crew(
        agents=list(agents.values()),
        tasks=tasks,
        verbose=True
    )
    return crew, sources_by_card
