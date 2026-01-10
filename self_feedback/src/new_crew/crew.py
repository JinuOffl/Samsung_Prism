from crewai import Agent, Crew, Process, Task, LLM
from crewai.project import CrewBase, agent, crew, task
import os
import time
from .tools.serper_tool import SerperSearchTool

# -------------------------
# Groq LLM Factory with Retry Logic
# -------------------------
def get_llm():
    return LLM(
        provider="groq",
        model=os.getenv("GROQ_MODEL_NAME", "llama-3.3-70b-versatile"),
        api_key=os.getenv("GROQ_API_KEY"),
        base_url=os.getenv("GROQ_API_BASE", "https://api.groq.com/openai/v1"),
        temperature=0.4,
        max_retries=3,  # Auto-retry on failures
        timeout=60
    )

serper_tool = SerperSearchTool()

@CrewBase
class OrganizationFeedbackCrew:
    """Crew to analyze organization feedback using REAL online data via Serper API"""

    @agent
    def feedback_collector(self) -> Agent:
        return Agent(
            config=self.agents_config["feedback_collector"],
            llm=get_llm(),
            tools=[serper_tool],
            max_iter=3,  # Increased from 2
            max_execution_time=240,  # Increased timeout
            allow_delegation=False,
            verbose=True
        )

    @agent
    def industry_analyst(self) -> Agent:
        return Agent(
            config=self.agents_config["industry_analyst"],
            llm=get_llm(),
            tools=[serper_tool],
            max_iter=3,
            max_execution_time=240,
            allow_delegation=False,
            verbose=True
        )

    @agent
    def insight_synthesizer(self) -> Agent:
        return Agent(
            config=self.agents_config["insight_synthesizer"],
            llm=get_llm(),
            tools=[],
            max_iter=2,
            max_execution_time=180,
            allow_delegation=False,
            verbose=True
        )

    @task
    def collect_user_feedback(self) -> Task:
        return Task(config=self.tasks_config["collect_user_feedback"])

    @task
    def analyze_industry_feedback(self) -> Task:
        return Task(config=self.tasks_config["analyze_industry_feedback"])

    @task
    def synthesize_final_insights(self) -> Task:
        return Task(config=self.tasks_config["synthesize_final_insights"])

    @crew
    def crew(self) -> Crew:
        """Create crew with retry logic for rate limits"""
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True
        )

    def _interpolate_task_attributes(self, task_obj, company_name: str):
        """Manually interpolate {{ company_name }} in task object attributes"""
        if hasattr(task_obj, 'description') and task_obj.description:
            task_obj.description = task_obj.description.replace("{{ company_name }}", company_name)
        if hasattr(task_obj, 'expected_output') and task_obj.expected_output:
            task_obj.expected_output = task_obj.expected_output.replace("{{ company_name }}", company_name)

    def kickoff_with_retry(self, inputs: dict, max_retries: int = 3):
        """
        Execute crew with automatic retry on rate limit errors
        """
        company_name = inputs.get("company_name", "")
        
        # Create crew instance
        crew_instance = self.crew()
        
        # Manually interpolate all task descriptions and expected outputs
        for task_obj in crew_instance.tasks:
            self._interpolate_task_attributes(task_obj, company_name)
        
        for attempt in range(max_retries):
            try:
                print(f"\n🚀 Attempt {attempt + 1}/{max_retries} - Starting crew execution...")
                result = crew_instance.kickoff(inputs=inputs)
                print(f"\n✅ Crew execution completed successfully!")
                return result
                
            except Exception as e:
                error_str = str(e).lower()
                
                # Check if it's a rate limit error
                if "rate limit" in error_str or "rate_limit_exceeded" in error_str:
                    if attempt < max_retries - 1:
                        # Calculate exponential backoff: 20s, 40s, 80s
                        wait_time = 20 * (2 ** attempt)
                        print(f"\n⚠️  Rate limit hit. Waiting {wait_time} seconds before retry {attempt + 2}/{max_retries}...")
                        time.sleep(wait_time)
                        continue
                    else:
                        print(f"\n❌ Rate limit exceeded after {max_retries} attempts.")
                        raise Exception(f"Rate limit exceeded after {max_retries} retries. Please try again later or upgrade your Groq tier.")
                
                # Check for empty response errors
                elif "none or empty" in error_str or "invalid response" in error_str:
                    if attempt < max_retries - 1:
                        wait_time = 10 * (attempt + 1)
                        print(f"\n⚠️  Empty LLM response. Waiting {wait_time} seconds before retry {attempt + 2}/{max_retries}...")
                        time.sleep(wait_time)
                        continue
                    else:
                        raise Exception("LLM returned empty responses after multiple retries. Please check your API configuration.")
                
                # For other errors, raise immediately
                else:
                    raise e
        
        raise Exception(f"Crew execution failed after {max_retries} attempts")
