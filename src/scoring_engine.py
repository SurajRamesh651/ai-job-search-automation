import json
from pathlib import Path


# Load candidate profile
with open("output/candidate_profile.json", "r", encoding="utf-8") as file:
    candidate = json.load(file)


# Load job descriptions
with open("data/jobs.json", "r", encoding="utf-8") as file:
    jobs = json.load(file)


def normalize_skill(skill):
    """
    Normalize skill names for comparison.
    """

    return skill.lower().strip()


def calculate_job_score(candidate, job):

    # Extract candidate skills
    candidate_skills = {
        normalize_skill(skill)
        for skill in candidate.get("technical_skills", [])
    }

    # Extract required job skills
    required_skills = job.get("required_skills", [])

    matching_skills = []
    missing_skills = []

    # Compare candidate skills with job requirements
    for skill in required_skills:

        normalized = normalize_skill(skill)

        if normalized in candidate_skills:

            matching_skills.append(skill)

        else:

            missing_skills.append(skill)

    # Calculate score
    total_skills = len(required_skills)

    if total_skills == 0:
        score = 0

    else:
        score = round(
            len(matching_skills) / total_skills * 100
        )

    return {
        "job_id": job["job_id"],
        "company": job["company"],
        "role": job["role"],
        "location": job["location"],
        "match_score": score,
        "matching_skills": matching_skills,
        "missing_skills": missing_skills
    }


# Evaluate all jobs
results = []

for job in jobs:

    result = calculate_job_score(candidate, job)

    results.append(result)


# Rank jobs by score
results.sort(
    key=lambda item: item["match_score"],
    reverse=True
)


# Display results
print("\n========== DETERMINISTIC JOB MATCHING ==========\n")

for result in results:

    print(f"Role: {result['role']}")

    print(f"Company: {result['company']}")

    print(f"Match Score: {result['match_score']}%")

    print("Matching Skills:", result["matching_skills"])

    print("Missing Skills:", result["missing_skills"])

    print("-" * 60)


# Save results
output_dir = Path("output")
output_dir.mkdir(parents=True, exist_ok=True)

output_file = output_dir / "scored_jobs.json"

with open(output_file, "w", encoding="utf-8") as file:

    json.dump(
        results,
        file,
        indent=4
    )

print("\nScoring completed!")

print("Results saved at:", output_file.resolve())