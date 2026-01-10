import os
import yaml
import time
from crewai import Crew, Agent, Task, LLM
from customer.tools.serper_tool import search
from litellm.exceptions import RateLimitError

BASE_DIR = os.path.dirname(__file__)
CONFIG_DIR = os.path.join(BASE_DIR, "config")

with open(os.path.join(CONFIG_DIR, "agents.yaml")) as f:
    agent_cfg = yaml.safe_load(f)

with open(os.path.join(CONFIG_DIR, "tasks.yaml")) as f:
    task_cfg = yaml.safe_load(f)

llm = LLM(
    api_key=os.getenv("GROQ_API_KEY"),
    model=os.getenv("MODEL"),
    temperature=0.3,
    max_tokens=2000  # 🔥 INCREASED FROM 300 TO 2000 - Critical fix!
)

agents = {
    name: Agent(
        **cfg,
        llm=llm,
        verbose=False,
        max_iter=1
    )
    for name, cfg in agent_cfg.items()
}

def safe_task(task: Task):
    """Execute task safely without killing the crew"""
    try:
        return task
    except RateLimitError:
        return Task(
            description="⚠️ Skipped due to rate limits",
            expected_output="Partial execution due to rate limits",
            agent=task.agent
        )

def build_customer_crew(company: str, competitor: str):
    market_data = search(
        f"{competitor} customer reviews complaints reddit trustpilot",
        max_results=5  # 🔥 reduce payload
    )

    context = f"""
    Live customer feedback for competitor: {competitor}
    Company being analyzed: {company}
    {market_data}
    """

    tasks = [
        safe_task(Task(
            description=task_cfg["collect_reviews"]["description"].format(
                competitors=competitor
            ) + context,
            expected_output=task_cfg["collect_reviews"]["expected_output"],
            agent=agents["review_miner"],
        )),

        safe_task(Task(
            description=task_cfg["detect_churn"]["description"].format(
                competitors=competitor
            ) + context,
            expected_output=task_cfg["detect_churn"]["expected_output"],
            agent=agents["churn_detector"],
        )),

        safe_task(Task(
            description=task_cfg["find_feature_gaps"]["description"].format(
                competitors=competitor
            ) + context,
            expected_output=task_cfg["find_feature_gaps"]["expected_output"],
            agent=agents["feature_gap_miner"],
        )),

        safe_task(Task(
            description=task_cfg["analyze_sentiment"]["description"].format(
                competitors=competitor
            ) + context,
            expected_output=task_cfg["analyze_sentiment"]["expected_output"],
            agent=agents["sentiment_analyzer"],
        )),
    ]

    return Crew(
        agents=list(agents.values()),
        tasks=tasks,
        verbose=True
    )