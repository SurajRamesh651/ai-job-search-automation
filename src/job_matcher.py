import os
import json

from pathlib import Path
from dotenv import load_dotenv

from pydantic import BaseModel, Field

from crewai import Agent, Task, Crew, Process, LLM


# Load environment variables
load_dotenv()


# Define the structure of individual job matches
class JobMatch(BaseModel):

    job_id: str

    company: str

    role: str

    match_score: int = Field(ge=0, le=100)

    matching_skills: list[str]

    missing_skills: list[str]

    explanation: str

    recommendation: str


# Define the overall report
class JobMatchReport(BaseModel):

    matches: list[JobMatch]


# Read candidate profile
with open("output/candidate_profile.json", "r", encoding="utf-8") as file:

    candidate = json.load(file)


# Read job descriptions
with open("data/jobs.json", "r", encoding="utf-8") as file:

    jobs = json.load(file)


# Configure LLM
llm = LLM(

    model="openrouter/openrouter/free",

    api_key=os.getenv("OPENROUTER_API_KEY"),

    base_url="https://openrouter.ai/api/v1"
)


# Create Job Matching Agent
job_matcher = Agent(

    role="Technical Job Matching Specialist",

    goal="Evaluate candidate suitability for technical job openings.",

    backstory="""
    You are an experienced technical recruiter.

    You specialize in Data Engineering,
    Data Science, Machine Learning and GenAI recruitment.

    You compare candidate skills against job requirements.

    Never invent candidate skills or experience.

    Clearly identify matching and missing skills.
    """,

    llm=llm,

    verbose=True
)


# Create matching task
matching_task = Task(

    description=f"""
    Evaluate the candidate against the provided job descriptions.

    CANDIDATE PROFILE:

    {json.dumps(candidate, indent=2)}

    JOB DESCRIPTIONS:

    {json.dumps(jobs, indent=2)}

    Instructions:

    1. Evaluate every job separately.
    2. Compare required skills with candidate skills.
    3. Identify matching skills.
    4. Identify missing skills.
    5. Assign a match score between 0 and 100.
    6. Explain why the candidate matches or does not match.
    7. Recommend whether the candidate should apply.

    IMPORTANT:

    - Only use skills supported by the candidate profile.
    - Do not assume missing skills are present.
    - Do not invent years of experience.
    - Do not confuse a suggested job role with proven experience.
    - Match score represents skill and experience fit,
      not probability of getting hired.
    - These scores are preliminary estimates.
    """,

    expected_output="A structured report ranking all jobs by suitability.",

    agent=job_matcher,

    output_pydantic=JobMatchReport
)


# Create Crew
crew = Crew(

    agents=[job_matcher],

    tasks=[matching_task],

    process=Process.sequential,

    verbose=True
)


# Execute the agent
result = crew.kickoff()


# Display results
print("\n========== JOB MATCHING RESULTS ==========\n")

if result.pydantic:

    report = result.pydantic

    # Sort jobs by match score
    sorted_matches = sorted(
        report.matches,
        key=lambda job: job.match_score,
        reverse=True
    )

    for job in sorted_matches:

        print(f"\nRole: {job.role}")

        print(f"Company: {job.company}")

        print(f"Match Score: {job.match_score}%")

        print("Matching Skills:", job.matching_skills)

        print("Missing Skills:", job.missing_skills)

        print("Explanation:", job.explanation)

        print("Recommendation:", job.recommendation)

        print("-" * 60)

    # Save results
    output_dir = Path("output")

    output_dir.mkdir(exist_ok=True)

    output_file = output_dir / "job_matching_results.json"

    with open(output_file, "w", encoding="utf-8") as file:

        json.dump(
            [job.model_dump() for job in sorted_matches],
            file,
            indent=4
        )

    print("\nJob matching report saved successfully!")

    print("Location:", output_file.resolve())

else:

    print("Job matching failed.")

    print(result.raw)