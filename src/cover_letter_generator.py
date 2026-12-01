import json

from crewai import Agent, Task, Crew, Process

from config import OUTPUT_DIR, get_llm, load_config, safe_filename
from top_jobs import select_top_jobs


APPS = load_config()["applications"]
MIN_WORDS, MAX_WORDS = APPS["cover_letter_words"]

with open(OUTPUT_DIR / "candidate_profile.json", "r", encoding="utf-8") as file:
    candidate = json.load(file)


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

    llm=get_llm(),

    verbose=True
)


highlights = "\n".join(f"- {h}" for h in APPS["highlights"]) or "- (none provided)"


def write_letter(job, job_details):

    task = Task(

        description=f"""
        Write a cover letter for this job.

        CANDIDATE PROFILE:
        {json.dumps(candidate, indent=2)}

        JOB DETAILS:
        {json.dumps(job_details, indent=2)}

        JOB MATCH ANALYSIS:
        {json.dumps(job, indent=2)}

        THE CANDIDATE'S KEY HIGHLIGHTS (pick the 2-3 most relevant
        to THIS job; do not list them all):
        {highlights}

        Requirements:

        1. Address the company and role by name.
        2. Open with why this specific role fits the candidate's work,
           not a generic "I am writing to apply".
        3. Connect the chosen highlights directly to the job's requirements.
        4. If there are missing skills, briefly and honestly show how
           adjacent experience transfers - do not claim the skill.
        5. Close professionally with the candidate's name.

        Important:
        - Tone: {APPS["tone"]}.
        - Do not invent recruiter names.
        - Do not invent qualifications.
        - Do not claim skills absent from the profile.
        - Do not invent company-specific information.
        - Keep the letter between {MIN_WORDS} and {MAX_WORDS} words.
        """,

        expected_output="A personalized professional cover letter.",

        agent=cover_letter_agent
    )

    crew = Crew(
        agents=[cover_letter_agent],
        tasks=[task],
        process=Process.sequential,
        verbose=True
    )

    return crew.kickoff()


if __name__ == "__main__":

    out_dir = OUTPUT_DIR / "applications"
    out_dir.mkdir(parents=True, exist_ok=True)

    for job, details in select_top_jobs():

        print(f"\nWriting cover letter for: {job['role']} at {job['company']}")

        result = write_letter(job, details)

        output_file = out_dir / (
            f"cover_letter_{safe_filename(job['company'])}_{safe_filename(job['role'])}.txt"
        )
        output_file.write_text(str(result), encoding="utf-8")

        print("\nSaved at:", output_file.resolve())
