import os
from dotenv import load_dotenv

from pydantic import BaseModel, Field
from crewai import Agent, Task, Crew, Process, LLM

from resume_parser import extract_resume_text


# Load environment variables
load_dotenv()


# Define the structure of our candidate profile
class CandidateProfile(BaseModel):

    full_name: str | None = None

    location: str | None = None

    technical_skills: list[str] = Field(default_factory=list)

    work_experience: list[str] = Field(default_factory=list)

    education: list[str] = Field(default_factory=list)

    certifications: list[str] = Field(default_factory=list)

    projects: list[str] = Field(default_factory=list)

    recommended_roles: list[str] = Field(default_factory=list)

    missing_information: list[str] = Field(default_factory=list)


# Configure OpenRouter
llm = LLM(
    model="openrouter/openrouter/free",
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1"
)


# Create Resume Analyst agent
resume_analyst = Agent(

    role="Professional Resume Analyst",

    goal="Extract accurate candidate information from resumes.",

    backstory="""
    You are an experienced technical recruiter.

    You analyse resumes for Data Science,
    Machine Learning, Data Engineering and GenAI roles.

    You must extract information accurately.
    Never invent skills, projects, experience or certifications.
    If information is unavailable, leave it empty.
    """,

    llm=llm,

    verbose=True
)


# Read the actual resume
resume_text = extract_resume_text("data/resume.pdf")


# Create the task
analyse_resume = Task(

    description=f"""
    Analyse the following resume.

    Extract the candidate's information into the
    required structured format.

    Important rules:
    1. Only include skills explicitly supported by the resume.
    2. Do not invent years of experience.
    3. Do not assume technologies that are not mentioned.
    4. Keep work experience and projects separate.
    5. Recommended roles can be suggested based on actual skills.
    6. If information is unavailable, leave it empty.

    RESUME CONTENT:

    {resume_text}
    """,

    expected_output="A validated candidate profile.",

    agent=resume_analyst,

    output_pydantic=CandidateProfile
)


# Create Crew
crew = Crew(

    agents=[resume_analyst],

    tasks=[analyse_resume],

    process=Process.sequential,

    verbose=True
)


# Execute
result = crew.kickoff()


# Display structured result
print("\n========== STRUCTURED CANDIDATE PROFILE ==========\n")

import json
from pathlib import Path

print("\n========== STRUCTURED CANDIDATE PROFILE ==========\n")

if result.pydantic:

    profile = result.pydantic

    # Display profile
    print(profile.model_dump_json(indent=4))

    # Create output directory if it doesn't exist
    output_dir = Path("output")
    output_dir.mkdir(parents=True, exist_ok=True)

    # Save profile as JSON
    output_file = output_dir / "candidate_profile.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(
            profile.model_dump(),
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nSUCCESS: Candidate profile saved!")
    print("File location:", output_file.resolve())

else:

    print("Structured output was not returned.")
    print(result.raw)
