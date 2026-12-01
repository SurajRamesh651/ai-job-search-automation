import json

from crewai import Agent, Task, Crew, Process

from config import OUTPUT_DIR, get_llm, load_config

PREFS = load_config()


llm = get_llm()


# Load candidate profile
with open(
    OUTPUT_DIR / "candidate_profile.json",
    "r",
    encoding="utf-8"
) as file:

    candidate = json.load(file)


# Load evidence-based scores
with open(
    OUTPUT_DIR / "evidence_scored_jobs.json",
    "r",
    encoding="utf-8"
) as file:

    jobs = json.load(file)


# Create AI agent
job_recommender = Agent(

    role="Technical Job Recommendation Specialist",

    goal=(
        "Evaluate job opportunities against the candidate's "
        "actual skills, projects and work experience."
    ),

    backstory="""
    You are an experienced technical recruiter
    specialising in AI, GenAI, Machine Learning
    and Data Engineering.

    You evaluate candidates based on actual evidence.

    Never invent skills, experience or projects.

    Never assume that a skill is known just because
    it appears in a job description.

    Distinguish between demonstrated experience
    and missing skills.

    A match score is not a probability of selection.
    """,

    llm=llm,

    verbose=True
)


# Create recommendation task
recommendation_task = Task(

    description=f"""
    Analyse the following candidate profile and job listings.

    CANDIDATE PROFILE:
    {json.dumps(candidate, indent=2)}

    CANDIDATE'S PERSONAL PREFERENCES:
    - Target roles: {", ".join(PREFS["search"]["roles"])}
    - Most preferred: {", ".join(PREFS["scoring"]["preferred_roles"])}
    - Skills they want to use next: {", ".join(PREFS["scoring"]["wanted_skills"])}

    JOB LISTINGS (ranked by priority_score = evidence match_score
    plus a small bonus for the candidate's preferences):
    {json.dumps(jobs[:10], indent=2)}

    For each job, provide:

    1. Job title and company.
    2. Evidence-based match score.
    3. Why the candidate matches.
    4. Relevant work experience.
    5. Relevant projects.
    6. Missing skills.
    7. Potential concerns.
    8. Recommendation: APPLY, CONSIDER or SKIP.

    Important:
    - Do not invent information.
    - Use only the supplied candidate profile and job data.
    - Do not change the calculated match score.
    - Explain when evidence is insufficient.
    - Say how well each job fits the candidate's stated preferences.
    - Finish with a short "Top 3 to apply this week" list.

    Return clear, structured recommendations.
    """,

    expected_output=(
        "A detailed job recommendation report "
        "for the top 10 job opportunities."
    ),

    agent=job_recommender
)


# Execute AI agent
crew = Crew(

    agents=[job_recommender],

    tasks=[recommendation_task],

    process=Process.sequential,

    verbose=True
)


result = crew.kickoff()


# Save recommendations
OUTPUT_DIR.mkdir(exist_ok=True)

output_file = OUTPUT_DIR / "job_recommendations.txt"

with open(
    output_file,
    "w",
    encoding="utf-8"
) as file:

    file.write(str(result))


print("\n========== JOB RECOMMENDATIONS ==========\n")

print(result)

print("\nRecommendations saved at:")
print(output_file.resolve())