import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # make src/ importable

from config import get_llm, load_config  # noqa: E402

from crewai import Agent  # noqa: E402

llm = get_llm()

# Create Orchestrator Agent
orchestrator = Agent(
    role="AI Job Search Workflow Orchestrator",

    goal="""
    Coordinate specialized AI agents to help candidates
    discover suitable jobs, evaluate job requirements,
    and prepare personalized job applications.
    """,

    backstory="""
    You are an experienced AI workflow coordinator.

    You manage a team of specialized AI agents.

    You understand candidate profiles, job requirements,
    skill matching, and application preparation.

    You decide which task should be performed next
    based on the available information and task results.

    You prioritize accuracy and never invent candidate
    qualifications or professional experience.
    """,

    llm=llm,
    verbose=True,
    allow_delegation=True
)

print("Orchestrator Agent created successfully!")
print("Role:", orchestrator.role)
print("Goal:", orchestrator.goal)