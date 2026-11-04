import json
import re
from pathlib import Path


# Load candidate profile
with open("output/candidate_profile.json", "r", encoding="utf-8") as file:
    candidate = json.load(file)


# Load filtered jobs
with open("output/filtered_jobs.json", "r", encoding="utf-8") as file:
    jobs = json.load(file)


SKILL_ALIASES = {
    "Python": ["python"],
    "SQL": ["sql"],
    "PySpark": ["pyspark"],
    "Spark": ["spark"],
    "Databricks": ["databricks"],
    "AWS": ["aws", "amazon web services"],
    "Machine Learning": ["machine learning"],
    "Deep Learning": ["deep learning"],
    "TensorFlow": ["tensorflow"],
    "PyTorch": ["pytorch"],
    "Scikit-learn": ["scikit-learn", "sklearn"],
    "RAG": ["rag", "retrieval augmented generation"],
    "LLM": ["llm", "large language model"],
    "LangChain": ["langchain"],
    "LangGraph": ["langgraph"],
    "Prompt Engineering": ["prompt engineering"],
    "Vector Databases": ["vector database", "vector store"],
    "REST APIs": ["rest api", "restful api"],
    "Docker": ["docker"],
    "Airflow": ["airflow"],
    "ETL": ["etl"],
    "PostgreSQL": ["postgresql"],
    "MongoDB": ["mongodb"]
}


def extract_skills(text):

    text = text.lower()
    found = []

    for skill, aliases in SKILL_ALIASES.items():

        for alias in aliases:

            pattern = r"(?<!\w)" + re.escape(alias) + r"(?!\w)"

            if re.search(pattern, text):
                found.append(skill)
                break

    return set(found)


def calculate_score(candidate, job):

    description = job.get("description") or ""

    # Extract candidate evidence
    candidate_skills = extract_skills(
        " ".join(candidate.get("technical_skills", []))
    )

    experience_text = " ".join(
        candidate.get("work_experience", [])
    )

    project_text = " ".join(
        candidate.get("projects", [])
    )

    education_text = " ".join(
        candidate.get("education", []) +
        candidate.get("certifications", [])
    )

    # Extract skills from each section
    experience_skills = extract_skills(experience_text)
    project_skills = extract_skills(project_text)
    education_skills = extract_skills(education_text)

    job_skills = extract_skills(description)

    # Calculate skill coverage
    if job_skills:
        skill_score = (
            len(candidate_skills.intersection(job_skills))
            / len(job_skills)
        ) * 100
    else:
        skill_score = 0

    # Evidence coverage
    experience_score = (
        len(experience_skills.intersection(job_skills))
        / len(job_skills) * 100
        if job_skills else 0
    )

    project_score = (
        len(project_skills.intersection(job_skills))
        / len(job_skills) * 100
        if job_skills else 0
    )

    education_score = (
        len(education_skills.intersection(job_skills))
        / len(job_skills) * 100
        if job_skills else 0
    )

    # Weighted score
    final_score = (
        skill_score * 0.50 +
        experience_score * 0.25 +
        project_score * 0.15 +
        education_score * 0.10
    )

    return {
        "job_id": job.get("job_id"),
        "company": job.get("company"),
        "role": job.get("role"),
        "location": job.get("location"),
        "match_score": round(final_score, 2),
        "skill_score": round(skill_score, 2),
        "experience_score": round(experience_score, 2),
        "project_score": round(project_score, 2),
        "education_score": round(education_score, 2),
        "matching_skills": sorted(candidate_skills.intersection(job_skills)),
        "missing_skills": sorted(job_skills - candidate_skills),
        "application_url": job.get("application_url")
    }


results = [
    calculate_score(candidate, job)
    for job in jobs
]

results.sort(
    key=lambda item: item["match_score"],
    reverse=True
)


output_file = Path("output/evidence_scored_jobs.json")

with open(output_file, "w", encoding="utf-8") as file:
    json.dump(results, file, indent=4, ensure_ascii=False)


print("\n========== EVIDENCE-BASED JOB SCORES ==========\n")

for job in results[:10]:

    print("Role:", job["role"])
    print("Company:", job["company"])
    print("Overall Score:", job["match_score"], "%")
    print("Technical Skills:", job["skill_score"], "%")
    print("Experience:", job["experience_score"], "%")
    print("Projects:", job["project_score"], "%")
    print("Education:", job["education_score"], "%")
    print("Missing Skills:", job["missing_skills"])
    print("-" * 60)


print("\nResults saved:", output_file.resolve())