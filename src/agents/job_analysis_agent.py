import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # make src/ importable

from config import get_llm, load_config  # noqa: E402

import json  # noqa: E402

from crewai import Agent  # noqa: E402

llm = get_llm()


# Load candidate profile
def load_candidate_profile():

    profile_path = Path(__file__).resolve().parents[2] / "output" / "candidate_profile.json"

    with open(profile_path, "r", encoding="utf-8") as file:
        return json.load(file)


candidate_profile = load_candidate_profile()


job_analysis_agent = Agent(

    role="AI Job Fit Analyst",

    goal="""
    Analyze job descriptions against the candidate's
    actual skills, experience, projects and education.

    Identify matching skills, missing skills and
    relevant experience.

    Provide evidence-based job fit recommendations.
    """,

    backstory="""
    You are an experienced technical recruitment analyst.

    You specialize in evaluating candidates for:

    - GenAI Engineer
    - AI Engineer
    - Machine Learning Engineer
    - Data Scientist
    - Data Engineer

    You carefully compare job requirements with
    candidate qualifications.

    Never invent skills, experience or achievements.

    Clearly distinguish between:
    - Skills the candidate possesses
    - Skills the candidate lacks
    - Skills that cannot be verified
    """,

    llm=llm,

    verbose=True
)


print("Job Analysis Agent created successfully!")
print("Role:", job_analysis_agent.role)