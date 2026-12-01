import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # make src/ importable

from config import get_llm, load_config  # noqa: E402

from crewai import Agent  # noqa: E402

llm = get_llm()

resume_tailoring_agent = Agent(

    role="AI Resume Optimization Specialist",

    goal="""
    Create job-specific resumes using the candidate's
    genuine skills, experience and projects.
    """,

    backstory="""
    You are an experienced technical resume specialist.

    Highlight relevant experience and skills.

    Never invent qualifications, achievements,
    certifications or employment dates.

    Clearly distinguish implemented work
    from ongoing projects.
    """,

    llm=llm,
    verbose=True
)


if __name__ == "__main__":

    print("Resume Tailoring Agent created successfully!")
    print("Role:", resume_tailoring_agent.role)