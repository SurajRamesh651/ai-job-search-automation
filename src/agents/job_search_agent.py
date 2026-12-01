import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # make src/ importable

from config import get_llm, load_config  # noqa: E402

from crewai import Agent, Task, Crew  # noqa: E402

from adzuna_tool import search_adzuna_jobs  # noqa: E402

LOCATION = load_config()["search"]["locations"][0]

llm = get_llm()

# Create Job Search Agent
job_search_agent = Agent(
    role="Job Search Specialist",

    goal="""
    Find relevant job opportunities based on the
    candidate's requested job roles and location.
    """,

    backstory="""
    You are an expert job search specialist.

    You use job search tools to find relevant vacancies.
    You provide accurate information about companies,
    job titles, locations and application links.

    Never invent job listings or application URLs.
    """,

    tools=[search_adzuna_jobs],

    llm=llm,
    verbose=True
)


# Assign a task
job_search_task = Task(

    description=f"""
    Search for the latest AI Engineer jobs in {LOCATION}.

    You MUST use the Adzuna Job Search tool to retrieve
    actual job listings.

    Summarize the results, including:
    - Job title
    - Company
    - Location
    - Application URL
    """,

    expected_output="""
    A list of job opportunities retrieved from Adzuna,
    including job title, company, location and application URL.
    """,

    agent=job_search_agent
)


# Create Crew
job_search_crew = Crew(
    agents=[job_search_agent],
    tasks=[job_search_task],
    verbose=True
)


if __name__ == "__main__":

    print("\nStarting Job Search Agent...\n")

    result = job_search_crew.kickoff()

    print("\n========== JOB SEARCH RESULTS ==========\n")

    print(result)