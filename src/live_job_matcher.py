import json
import re

from pathlib import Path


# Load candidate profile
with open(
    "output/candidate_profile.json",
    "r",
    encoding="utf-8"
) as file:

    candidate = json.load(file)


# Load live jobs
with open(
    "output/filtered_jobs.json",
    "r",
    encoding="utf-8"
) as file:

    jobs = json.load(file)


# Define skill dictionary and aliases
SKILL_ALIASES = {

    "Python": ["python"],

    "SQL": ["sql"],

    "PySpark": ["pyspark"],

    "Spark": ["spark"],

    "Databricks": ["databricks"],

    "AWS": ["aws", "amazon web services"],

    "Azure": ["azure"],

    "Machine Learning": ["machine learning"],

    "Deep Learning": ["deep learning"],

    "TensorFlow": ["tensorflow"],

    "PyTorch": ["pytorch"],

    "Scikit-learn": ["scikit-learn", "sklearn"],

    "RAG": ["rag", "retrieval augmented generation"],

    "LLM": [
        "llm",
        "large language model",
        "large language models"
    ],

    "LangChain": ["langchain"],

    "LangGraph": ["langgraph"],

    "Prompt Engineering": ["prompt engineering"],

    "Vector Databases": [
        "vector database",
        "vector databases",
        "vector store",
        "vector stores"
    ],

    "REST APIs": [
        "rest api",
        "rest apis",
        "restful api",
        "restful apis"
    ],

    "Docker": ["docker"],

    "Kubernetes": ["kubernetes"],

    "Airflow": ["airflow"],

    "ETL": ["etl"],

    "PostgreSQL": ["postgresql"],

    "MongoDB": ["mongodb"],

    "Power BI": ["power bi"],

    "Tableau": ["tableau"]
}


def normalize_text(text):

    return text.lower()


def extract_skills(text):

    text = normalize_text(text)

    extracted_skills = []

    for skill, aliases in SKILL_ALIASES.items():

        for alias in aliases:

            pattern = r"(?<!\w)" + re.escape(alias) + r"(?!\w)"

            if re.search(pattern, text):

                extracted_skills.append(skill)

                break

    return extracted_skills


def calculate_match(candidate, job):

    # Candidate skills
    candidate_skills = set(
        extract_skills(
            " ".join(candidate.get("technical_skills", []))
        )
    )

    # Job description
    job_description = job.get("description") or ""

    job_skills = set(
        extract_skills(job_description)
    )

    # Find matching and missing skills
    matching = candidate_skills.intersection(job_skills)

    missing = job_skills.difference(candidate_skills)

    # Calculate score
    if len(job_skills) == 0:

        score = 0

    else:

        score = round(
            len(matching) / len(job_skills) * 100
        )

    return {

        "job_id": job.get("job_id"),

        "company": job.get("company"),

        "role": job.get("role"),

        "location": job.get("location"),

        "match_score": score,

        "matching_skills": sorted(matching),

        "missing_skills": sorted(missing),

        "application_url": job.get("application_url"),

        "posted_date": job.get("posted_date"),

        "source": job.get("source")

    }


# Process all live jobs
results = []

for job in jobs:

    result = calculate_match(candidate, job)

    results.append(result)


# Rank jobs
results.sort(
    key=lambda item: item["match_score"],
    reverse=True
)


# Save results
output_dir = Path("output")

output_dir.mkdir(exist_ok=True)

output_file = output_dir / "live_scored_jobs.json"

with open(
    output_file,
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        results,
        file,
        indent=4,
        ensure_ascii=False
    )


# Display summary
print("\n========== LIVE JOB MATCHING RESULTS ==========\n")

print("Total jobs processed:", len(results))

print("\nTOP 10 MATCHING JOBS:\n")

for job in results[:10]:

    print("Role:", job["role"])

    print("Company:", job["company"])

    print("Location:", job["location"])

    print("Match Score:", str(job["match_score"]) + "%")

    print("Matching Skills:", job["matching_skills"])

    print("Missing Skills:", job["missing_skills"])

    print("Application URL:", job["application_url"])

    print("-" * 70)


print("\nMatching completed!")

print("Results saved at:", output_file.resolve())