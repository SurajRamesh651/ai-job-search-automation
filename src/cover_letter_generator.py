import os
import json

from pathlib import Path
from dotenv import load_dotenv

from crewai import Agent, Task, Crew, Process, LLM

load_dotenv()


# Configure OpenRouter
llm = LLM(
    model="openrouter/openrouter/free",
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1"
)


# Load candidate profile
with open("output/candidate_profile.json", "r", encoding="utf-8") as file:
    candidate = json.load(file)


# Load scored jobs
with open("output/evidence_scored_jobs.json", "r", encoding="utf-8") as file:
    scored_jobs = json.load(file)


# Load original job descriptions
with open("output/filtered_jobs.json", "r", encoding="utf-8") as file:
    filtered_jobs = json.load(file)


# Select the highest-scoring job
selected_job = scored_jobs[0]

# Find its complete job description
job_details = next(
    (
        job for job in filtered_jobs
        if job.get("job_id") == selected_job.get("job_id")
    ),
    None
)

if not job_details:
    raise ValueError("Original job description not found.")


print("Selected role:", selected_job["role"])
print("Company:", selected_job["company"])


# Create cover letter agent
cover_letter_agent = Agent(

    role="Professional Cover Letter Writer",

    goal="Create personalized and factually accurate cover letters.",

    backstory="""
    You are an experienced technical recruitment writer.

    You specialize in AI Engineering, GenAI,
    Machine Learning and Data Engineering.

    Your cover letters should be professional,
    natural and personalized.

    Never invent skills, achievements or experience.
    Never exaggerate the candidate's responsibilities.
    Avoid generic and repetitive statements.
    """,

    llm=llm,

    verbose=True
)


# Create cover letter task
cover_letter_task = Task(

    description=f"""
    Write a professional cover letter for this job.

    CANDIDATE PROFILE:
    {json.dumps(candidate, indent=2)}

    JOB DETAILS:
    {json.dumps(job_details, indent=2)}

    JOB MATCH ANALYSIS:
    {json.dumps(selected_job, indent=2)}

    Requirements:

    1. Address the company and role.
    2. Introduce the candidate naturally.
    3. Highlight relevant AI and GenAI experience.
    4. Mention the SAP/GRC RAG chatbot where relevant.
    5. Highlight Python and automation experience.
    6. Connect actual candidate experience to job requirements.
    7. Mention relevant achievements and metrics.
    8. Close professionally.

    Important:
    - Do not invent recruiter names.
    - Do not invent qualifications.
    - Do not claim skills absent from the profile.
    - Do not invent company-specific information.
    - Keep the letter between 250 and 350 words.
    - Use natural, human-like language.
    """,

    expected_output="A personalized professional cover letter.",

    agent=cover_letter_agent
)


# Execute agent
crew = Crew(
    agents=[cover_letter_agent],
    tasks=[cover_letter_task],
    process=Process.sequential,
    verbose=True
)

result = crew.kickoff()


# Save cover letter
output_dir = Path("output")
output_dir.mkdir(exist_ok=True)

company = selected_job.get("company", "company")
safe_company = "".join(
    character if character.isalnum() else "_"
    for character in company
)

output_file = output_dir / f"cover_letter_{safe_company}.txt"

with open(output_file, "w", encoding="utf-8") as file:
    file.write(str(result))


print("\n========== GENERATED COVER LETTER ==========\n")

print(result)

print("\nSaved at:", output_file.resolve())