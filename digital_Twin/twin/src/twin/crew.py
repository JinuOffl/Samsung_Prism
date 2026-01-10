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
# Crew Builder
# -------------------------
def build_twin_crew(company: str):

    llm = get_llm()

    agents = {
        name: Agent(**cfg, llm=llm)
        for name, cfg in agent_cfg.items()
    }

    market_data = search(f"{company} product roadmap pricing leaks future plans")

    context = f"""
    Live market intelligence for {company}:
    {market_data}
    """

    tasks = [
        Task(
            description=task_cfg["behavior_task"]["description"].format(company=company) + context,
            expected_output=task_cfg["behavior_task"]["expected_output"],
            agent=agents["behavior_modeler"],
        ),
        Task(
            description=task_cfg["roadmap_task"]["description"].format(company=company) + context,
            expected_output=task_cfg["roadmap_task"]["expected_output"],
            agent=agents["roadmap_predictor"],
        ),
        Task(
            description=task_cfg["pricing_task"]["description"].format(company=company) + context,
            expected_output=task_cfg["pricing_task"]["expected_output"],
            agent=agents["pricing_predictor"],
        ),
        Task(
            description=task_cfg["launch_task"]["description"].format(company=company) + context,
            expected_output=task_cfg["launch_task"]["expected_output"],
            agent=agents["launch_engine"],
        ),
    ]

    return Crew(
        agents=list(agents.values()),
        tasks=tasks,
        verbose=True
    )
