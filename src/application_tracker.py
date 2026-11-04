import json
import csv
from pathlib import Path
from datetime import date

# Input files
scored_file = Path("output/evidence_scored_jobs.json")
jobs_file = Path("output/filtered_jobs.json")

# Output file
tracker_file = Path("output/application_tracker.csv")

# Load scored jobs
with open(scored_file, "r", encoding="utf-8") as file:
    scored_jobs = json.load(file)

# Load original job details
with open(jobs_file, "r", encoding="utf-8") as file:
    all_jobs = json.load(file)

# Create a lookup using job ID
job_lookup = {
    job.get("job_id"): job
    for job in all_jobs
}

# CSV columns
fieldnames = [
    "job_id",
    "company",
    "role",
    "location",
    "match_score",
    "application_url",
    "status",
    "date_added",
    "notes"
]

# Read existing tracker to avoid duplicates
existing_ids = set()

if tracker_file.exists():
    with open(tracker_file, "r", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            existing_ids.add(row["job_id"])

# Add new jobs
new_jobs = []

for scored_job in scored_jobs:

    job_id = scored_job.get("job_id")

    if not job_id or job_id in existing_ids:
        continue

    job = job_lookup.get(job_id)

    if not job:
        continue

    score = scored_job.get(
        "overall_score",
        scored_job.get("match_score", scored_job.get("score", 0))
    )

    new_jobs.append({
        "job_id": job_id,
        "company": job.get("company", ""),
        "role": job.get("role", ""),
        "location": job.get("location", ""),
        "match_score": score,
        "application_url": job.get("application_url", ""),
        "status": "Not Applied",
        "date_added": str(date.today()),
        "notes": ""
    })

# Create file with headers if it doesn't exist
file_exists = tracker_file.exists()

with open(tracker_file, "a", newline="", encoding="utf-8") as file:

    writer = csv.DictWriter(file, fieldnames=fieldnames)

    if not file_exists:
        writer.writeheader()

    writer.writerows(new_jobs)

print("Application tracker updated successfully!")
print("New jobs added:", len(new_jobs))
print("Total previously tracked jobs:", len(existing_ids))
print("File location:", tracker_file.resolve())