import json
from pathlib import Path
from crewai import Crew, Task, Process

from orchestrator import orchestrator
from schemas import JobAnalysisReport
from job_search_agent import job_search_agent
from job_analysis_agent import job_analysis_agent, candidate_profile
from config import load_config


LOCATION = load_config()["search"]["locations"][0]
ROLES = ", ".join(load_config()["search"]["roles"])

# Convert candidate profile into text
profile_data = json.dumps(candidate_profile, indent=2)


# TASK 1: Search for jobs
job_search_task = Task(

    description=f"""
    Find vacancies in {LOCATION} for these roles: {ROLES}.

    Use the Adzuna Job Search tool to retrieve
    actual job listings.

    Return the following information for each job:
    - Job ID
    - Company
    - Job title
    - Location
    - Job description
    - Application URL
    """,

    expected_output="""
    Actual job listings retrieved using Adzuna,
    including their descriptions and application URLs.
    """
)
job_analysis_task = Task(

    description=f"""
    Analyze the job listings retrieved by the
    Job Search Agent.

    Compare them against this candidate profile:

    {profile_data}

    Evaluate each job based on:

    1. Matching technical skills
    2. Relevant work experience
    3. Relevant projects
    4. Missing technical skills
    5. Location suitability

    Give each job a match score between 0 and 100.

    Never invent candidate qualifications.

    Use the previous job-search task results
    as the source of job listings.
    """,

    expected_output="""
    A structured job analysis report containing
    company, role, match score, matching skills,
    missing skills, experience, recommendation
    and reasoning.
    """,

    context=[job_search_task],

    output_pydantic=JobAnalysisReport
)


# CREATE MULTI-AGENT CREW
multi_agent_crew = Crew(

    agents=[
        job_search_agent,
        job_analysis_agent
    ],

    tasks=[
        job_search_task,
        job_analysis_task
    ],

    process=Process.hierarchical,

    manager_agent=orchestrator,

    verbose=True
)


if __name__ == "__main__":

    print("\nStarting Multi-Agent Job Search System...\n")

    result = multi_agent_crew.kickoff()

    print("\n========== FINAL JOB ANALYSIS ==========\n")

    print(result)

    # Get structured Pydantic output
    if result.pydantic:

        report = result.pydantic.model_dump()

        # Create output directory
        output_dir = Path(__file__).resolve().parents[2] / "output"
        output_dir.mkdir(parents=True, exist_ok=True)

        # Save JSON
        output_file = output_dir / "job_analysis.json"

        with open(output_file, "w", encoding="utf-8") as file:

            json.dump(
                report,
                file,
                indent=4,
                ensure_ascii=False
            )

        print("\nJob analysis saved successfully!")
        print("File:", output_file.resolve())

    else:

        print("\nWarning: Structured output was not generated.")