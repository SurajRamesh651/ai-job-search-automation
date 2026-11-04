import os

from dotenv import load_dotenv
from crewai import Agent, LLM

# Load environment variables
load_dotenv()

# Configure OpenRouter
llm = LLM(
    model="openrouter/openrouter/free",
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1"
)

# Create our first agent
resume_analyst = Agent(
    role="Resume Analyst",
    goal="Analyse resumes and identify technical skills and experience.",
    backstory="""
    You are an experienced technical recruiter.
    You specialise in analysing Data Science,
    Machine Learning and GenAI resumes.
    """,
    llm=llm,
    verbose=True
)

# Give the agent a task
from crewai import Task

analyse_resume = Task(
    description="""
    Analyse the following candidate profile:

    Skills: Python, SQL, PySpark, Databricks,
    RAG, PostgreSQL and Generative AI.

    Identify:
    1. Technical skills
    2. Relevant experience
    3. Suitable job roles
    4. Skills that need improvement
    """,
    expected_output="A structured candidate profile.",
    agent=resume_analyst
)

# Execute the task
from crewai import Crew, Process

crew = Crew(
    agents=[resume_analyst],
    tasks=[analyse_resume],
    process=Process.sequential,
    verbose=True
)

result = crew.kickoff()

print("\nFINAL RESULT:")
print(result)