import json
import re

from config import OUTPUT_DIR, load_config


SCORING = load_config()["scoring"]
MIN_SKILLS_FOR_FULL_CONFIDENCE = 3


SKILL_ALIASES = {
    # Languages & data
    "Python": ["python"],
    "Pandas": ["pandas"],
    "NumPy": ["numpy"],
    "SQL": ["sql"],
    "PySpark": ["pyspark"],
    "Spark": ["spark", "apache spark"],
    "Databricks": ["databricks"],
    "ETL": ["etl", "elt", "data pipeline", "data pipelines"],
    "Airflow": ["airflow"],
    "PostgreSQL": ["postgresql", "postgres"],
    "MongoDB": ["mongodb"],
    "Power BI": ["power bi", "powerbi"],
    "Tableau": ["tableau"],
    # ML
    "Machine Learning": ["machine learning"],
    "Deep Learning": ["deep learning"],
    "NLP": ["nlp", "natural language processing"],
    "TensorFlow": ["tensorflow"],
    "PyTorch": ["pytorch"],
    "Scikit-learn": ["scikit-learn", "sklearn", "scikit learn"],
    "MLOps": ["mlops"],
    # GenAI
    "LLM": ["llm", "llms", "large language model", "large language models", "gpt"],
    "RAG": ["rag", "retrieval augmented generation", "retrieval-augmented generation"],
    "OpenAI": ["openai"],
    "Embeddings": ["embedding", "embeddings"],
    "Semantic Search": ["semantic search"],
    "Prompt Engineering": ["prompt engineering", "prompting"],
    "Agents": ["ai agent", "ai agents", "agentic", "multi-agent", "a2a"],
    "MCP": ["mcp", "model context protocol"],
    "LangChain": ["langchain"],
    "LangGraph": ["langgraph"],
    "CrewAI": ["crewai"],
    "Vector Databases": ["vector database", "vector databases", "vector store", "vector db",
                         "pinecone", "faiss", "chromadb", "weaviate", "pgvector"],
    # Engineering
    "Flask": ["flask"],
    "FastAPI": ["fastapi"],
    "REST APIs": ["rest api", "rest apis", "restful", "api development"],
    "Docker": ["docker"],
    "Kubernetes": ["kubernetes", "k8s"],
    "AWS": ["aws", "amazon web services"],
    "Azure": ["azure"],
    "GCP": ["gcp", "google cloud"],
    "Git": ["git", "github"],
    "ServiceNow": ["servicenow"],
    "SAP": ["sap"],
}

# Pre-compile patterns once
SKILL_PATTERNS = {
    skill: [re.compile(r"(?<!\w)" + re.escape(alias) + r"(?!\w)") for alias in aliases]
    for skill, aliases in SKILL_ALIASES.items()
}


def extract_skills(text):
    text = (text or "").lower()
    return {
        skill
        for skill, patterns in SKILL_PATTERNS.items()
        if any(p.search(text) for p in patterns)
    }


def coverage(evidence, job_skills):
    return len(evidence & job_skills) / len(job_skills) * 100 if job_skills else 0


def preference_bonus(job, job_skills):
    """Personal-preference bonus, reported separately from the evidence score."""
    bonus = 0
    reasons = []
    title = (job.get("role") or "").lower()

    if any(pref.lower() in title for pref in SCORING["preferred_roles"]):
        bonus += SCORING["preferred_role_bonus"]
        reasons.append("preferred role")

    wanted = {s for s in SCORING["wanted_skills"]} & job_skills
    if wanted:
        bonus += SCORING["wanted_skill_bonus"] * len(wanted)
        reasons.append("wanted skills: " + ", ".join(sorted(wanted)))

    return bonus, reasons


def calculate_score(candidate, job):

    job_skills = extract_skills(job.get("description"))

    experience_skills = extract_skills(" ".join(candidate.get("work_experience", [])))
    project_skills = extract_skills(" ".join(candidate.get("projects", [])))
    education_skills = extract_skills(
        " ".join(candidate.get("education", []) + candidate.get("certifications", []))
    )

    # Any skill evidenced anywhere on the resume counts as something you have
    candidate_skills = (
        extract_skills(" ".join(candidate.get("technical_skills", [])))
        | experience_skills
        | project_skills
        | education_skills
    )

    skill_score = coverage(candidate_skills, job_skills)
    experience_score = coverage(experience_skills, job_skills)
    project_score = coverage(project_skills, job_skills)
    education_score = coverage(education_skills, job_skills)

    match_score = (
        skill_score * 0.50 +
        experience_score * 0.25 +
        project_score * 0.15 +
        education_score * 0.10
    )

    # Adzuna only returns a snippet of the description. With very few detected
    # skills, "2 out of 2 matched" says little, so scale the score down.
    confidence = min(1.0, len(job_skills) / MIN_SKILLS_FOR_FULL_CONFIDENCE)
    match_score *= confidence

    bonus, bonus_reasons = preference_bonus(job, job_skills)

    return {
        "job_id": job.get("job_id"),
        "company": job.get("company"),
        "role": job.get("role"),
        "location": job.get("location"),
        "match_score": round(match_score, 2),
        "preference_bonus": bonus,
        "priority_score": round(min(match_score + bonus, 100), 2),
        "preference_reasons": bonus_reasons,
        "skill_score": round(skill_score, 2),
        "experience_score": round(experience_score, 2),
        "project_score": round(project_score, 2),
        "education_score": round(education_score, 2),
        "skills_detected_in_job": len(job_skills),
        "low_evidence": confidence < 1,
        "matching_skills": sorted(candidate_skills & job_skills),
        "missing_skills": sorted(job_skills - candidate_skills),
        "salary_min": job.get("salary_min"),
        "salary_max": job.get("salary_max"),
        "posted_date": job.get("posted_date"),
        "application_url": job.get("application_url")
    }


if __name__ == "__main__":

    with open(OUTPUT_DIR / "candidate_profile.json", "r", encoding="utf-8") as file:
        candidate = json.load(file)

    with open(OUTPUT_DIR / "filtered_jobs.json", "r", encoding="utf-8") as file:
        jobs = json.load(file)

    results = [calculate_score(candidate, job) for job in jobs]

    # Rank by evidence score + personal preference; ties broken by evidence score
    results.sort(key=lambda j: (j["priority_score"], j["match_score"]), reverse=True)

    output_file = OUTPUT_DIR / "evidence_scored_jobs.json"
    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4, ensure_ascii=False)

    print("\n========== EVIDENCE-BASED JOB SCORES ==========\n")

    for job in results[:10]:
        print("Role:", job["role"])
        print("Company:", job["company"])
        print(f"Priority: {job['priority_score']}%  "
              f"(evidence {job['match_score']}% + bonus {job['preference_bonus']})")
        if job["preference_reasons"]:
            print("Why prioritised:", "; ".join(job["preference_reasons"]))
        print("Matching Skills:", job["matching_skills"])
        print("Missing Skills:", job["missing_skills"])
        print("-" * 60)

    print("\nResults saved:", output_file.resolve())
