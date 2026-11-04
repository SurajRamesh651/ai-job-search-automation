import json
from pathlib import Path

# Load live jobs
input_file = Path("output/live_jobs.json")

with open(input_file, "r", encoding="utf-8") as file:
    jobs = json.load(file)

print("Total jobs before filtering:", len(jobs))


def is_valid_job(job):

    # Check whether essential information exists
    if not job.get("role"):
        return False

    if not job.get("company"):
        return False

    if not job.get("application_url"):
        return False

    # Check whether the job is in Bangalore
    location = (job.get("location") or "").lower()

    if "bangalore" not in location and "bengaluru" not in location:
        return False

    # Remove irrelevant roles
    role = job.get("role", "").lower()

    relevant_keywords = [
        "ai engineer",
        "genai",
        "machine learning",
        "data scientist",
        "data engineer"
    ]

    if not any(keyword in role for keyword in relevant_keywords):
        return False

    return True


# Filter jobs
filtered_jobs = [
    job for job in jobs
    if is_valid_job(job)
]

# Remove duplicates using job ID
unique_jobs = {}

for job in filtered_jobs:
    job_id = job.get("job_id")

    if job_id:
        unique_jobs[job_id] = job

final_jobs = list(unique_jobs.values())


# Save filtered jobs
output_dir = Path("output")
output_dir.mkdir(exist_ok=True)

output_file = output_dir / "filtered_jobs.json"

with open(output_file, "w", encoding="utf-8") as file:
    json.dump(final_jobs, file, indent=4, ensure_ascii=False)


print("\n========== FILTER SUMMARY ==========")
print("Original jobs:", len(jobs))
print("After filtering:", len(filtered_jobs))
print("Unique jobs:", len(final_jobs))
print("Saved to:", output_file.resolve())
print("Job filter script started!")