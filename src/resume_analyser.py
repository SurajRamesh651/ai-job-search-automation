import hashlib
import json
import sys

from pydantic import BaseModel, Field
from crewai import Agent, Task, Crew, Process

from config import OUTPUT_DIR, get_llm, resume_path
from resume_parser import extract_resume_text


# Skip the (slow, paid) LLM call when the resume hasn't changed since last run.
# Pass --force to re-analyse anyway.
RESUME_FILE = resume_path()
HASH_FILE = OUTPUT_DIR / ".resume_hash"
PROFILE_FILE = OUTPUT_DIR / "candidate_profile.json"
resume_hash = hashlib.sha256(RESUME_FILE.read_bytes()).hexdigest()

if (
    "--force" not in sys.argv
    and PROFILE_FILE.exists()
    and HASH_FILE.exists()
    and HASH_FILE.read_text().strip() == resume_hash
):
    print("Resume unchanged since last analysis - reusing", PROFILE_FILE)
    sys.exit(0)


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


llm = get_llm()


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
resume_text = extract_resume_text(RESUME_FILE)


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

if result.pydantic:

    profile = result.pydantic

    # Display profile
    print(profile.model_dump_json(indent=4))

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_file = PROFILE_FILE

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(
            profile.model_dump(),
            file,
            indent=4,
            ensure_ascii=False
        )

    HASH_FILE.write_text(resume_hash)

    print("\nSUCCESS: Candidate profile saved!")
    print("File location:", output_file.resolve())

else:

    print("Structured output was not returned.")
    print(result.raw)
    sys.exit(1)
