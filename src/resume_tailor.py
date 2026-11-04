import os
import json

from pathlib import Path
from dotenv import load_dotenv

from crewai import Agent, Task, Crew, Process, LLM

from resume_parser import extract_resume_text


load_dotenv()


# Configure OpenRouter
llm = LLM(
    model="openrouter/openrouter/free",
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1"
)


# Load original resume
resume_text = extract_resume_text("data/resume.pdf")


# Load candidate profile
with open(
    "output/candidate_profile.json",
    "r",
    encoding="utf-8"
) as file:
    candidate = json.load(file)


# Load evidence-based job scores
with open(
    "output/evidence_scored_jobs.json",
    "r",
    encoding="utf-8"
) as file:
    jobs = json.load(file)


# Select the job
selected_job = jobs[0]


print("Selected job:", selected_job["role"])
print("Company:", selected_job["company"])


# Create resume tailoring agent
resume_agent = Agent(

    role="Professional Technical Resume Writer",

    goal=(
        "Tailor resumes for technical job opportunities "
        "while maintaining complete factual accuracy."
    ),

    backstory="""
    You are an experienced technical resume writer.

    You specialize in AI Engineering, GenAI,
    Machine Learning and Data Engineering roles.

    Your responsibility is to improve the relevance
    and presentation of existing resume content.

    Strict rules:

    1. Never invent skills.
    2. Never invent work experience.
    3. Never invent projects.
    4. Never change employment dates.
    5. Never invent performance metrics.
    6. Do not claim expertise in technologies
       that are not supported by the resume.
    7. Preserve the original meaning of achievements.
    8. If information is missing, explicitly mention it.
    """,

    llm=llm,

    verbose=True
)


# Create resume tailoring task
tailoring_task = Task(

    description=f"""
    Tailor the candidate's resume for this job.

    ORIGINAL RESUME:
    {resume_text}

    CANDIDATE PROFILE:
    {json.dumps(candidate, indent=2)}

    TARGET JOB:
    {json.dumps(selected_job, indent=2)}

    Generate the following sections:

    1. Suggested professional summary.
    2. Relevant technical skills.
    3. Rewritten work experience bullet points.
    4. Relevant project descriptions.
    5. Missing skills or experience gaps.
    6. Changes made compared with the original resume.

    Important:

    - Use only facts from the original resume.
    - Prioritize experience relevant to the target job.
    - Do not add unsupported technologies.
    - Do not create fictional achievements.
    - Do not remove important factual information.
    - Keep the writing professional and concise.

    Return the complete tailored resume content.
    """,

    expected_output=(
        "A job-specific tailored resume with "
        "professional summary, skills, experience "
        "and projects, followed by a list of changes."
    ),

    agent=resume_agent
)


# Execute the agent
crew = Crew(

    agents=[resume_agent],

    tasks=[tailoring_task],

    process=Process.sequential,

    verbose=True
)


result = crew.kickoff()


# Save tailored resume content
output_dir = Path("output")
output_dir.mkdir(exist_ok=True)

output_file = output_dir / "tailored_resume.txt"

with open(
    output_file,
    "w",
    encoding="utf-8"
) as file:

    file.write(str(result))


print("\n========== TAILORED RESUME ==========\n")

print(result)

print("\nTailored resume saved at:")
print(output_file.resolve())