import json

from crewai import Agent, Task, Crew, Process

from config import OUTPUT_DIR, get_llm, load_config, resume_path, safe_filename
from resume_parser import extract_resume_text
from top_jobs import select_top_jobs


APPS = load_config()["applications"]

resume_text = extract_resume_text(resume_path())

with open(OUTPUT_DIR / "candidate_profile.json", "r", encoding="utf-8") as file:
    candidate = json.load(file)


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

    llm=get_llm(),

    verbose=True
)


def tailor_for(job, job_details):

    task = Task(

        description=f"""
        Tailor the candidate's resume for this job.

        ORIGINAL RESUME:
        {resume_text}

        CANDIDATE PROFILE:
        {json.dumps(candidate, indent=2)}

        TARGET JOB (match analysis):
        {json.dumps(job, indent=2)}

        TARGET JOB DESCRIPTION:
        {job_details.get("description", "")}

        Writing style: {APPS["tone"]}.

        Generate the following sections:

        1. Suggested professional summary (3 lines, aimed at this role).
        2. Relevant technical skills, ordered by relevance to this job.
        3. Rewritten work experience bullet points, most relevant first,
           using the job description's terminology where it truthfully applies.
        4. Relevant project descriptions.
        5. Missing skills or experience gaps, with an honest note on how
           to address each one in an interview.
        6. Changes made compared with the original resume.

        Important:

        - Use only facts from the original resume.
        - Do not add unsupported technologies.
        - Do not create fictional achievements.
        - Do not remove important factual information.
        """,

        expected_output=(
            "A job-specific tailored resume with professional summary, "
            "skills, experience and projects, followed by a list of changes."
        ),

        agent=resume_agent
    )

    crew = Crew(
        agents=[resume_agent],
        tasks=[task],
        process=Process.sequential,
        verbose=True
    )

    return crew.kickoff()


if __name__ == "__main__":

    out_dir = OUTPUT_DIR / "applications"
    out_dir.mkdir(parents=True, exist_ok=True)

    for job, details in select_top_jobs():

        print(f"\nTailoring resume for: {job['role']} at {job['company']}")

        result = tailor_for(job, details)

        output_file = out_dir / (
            f"resume_{safe_filename(job['company'])}_{safe_filename(job['role'])}.txt"
        )
        output_file.write_text(str(result), encoding="utf-8")

        print("\nTailored resume saved at:", output_file.resolve())
