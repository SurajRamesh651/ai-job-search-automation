import os
import json
import requests

from dotenv import load_dotenv
from pathlib import Path


# Load environment variables
load_dotenv()

APP_ID = os.getenv("ADZUNA_APP_ID")
APP_KEY = os.getenv("ADZUNA_APP_KEY")


# Search configuration
SEARCH_ROLES = [
    "GenAI Engineer",
    "Data Scientist",
    "Machine Learning Engineer",
    "AI Engineer",
    "Data Engineer"
]

LOCATION = "Bangalore"


def search_jobs(role):

    url = "https://api.adzuna.com/v1/api/jobs/in/search/1"

    params = {
        "app_id": APP_ID,
        "app_key": APP_KEY,
        "results_per_page": 20,
        "what": role,
        "where": LOCATION,
        "content-type": "application/json"
    }

    response = requests.get(
        url,
        params=params,
        timeout=30
    )

    response.raise_for_status()

    return response.json()


def normalize_job(job):

    return {
        "job_id": str(job.get("id", "")),
        "company": job.get("company", {}).get("display_name"),
        "role": job.get("title"),
        "location": job.get("location", {}).get("display_name"),
        "description": job.get("description"),
        "salary_min": job.get("salary_min"),
        "salary_max": job.get("salary_max"),
        "posted_date": job.get("created"),
        "application_url": job.get("redirect_url"),
        "source": "Adzuna"
    }


def discover_jobs():

    all_jobs = {}

    for role in SEARCH_ROLES:

        print(f"\nSearching for: {role}")

        try:

            data = search_jobs(role)

            jobs = data.get("results", [])

            print(f"Jobs found: {len(jobs)}")

            for job in jobs:

                normalized = normalize_job(job)

                job_id = normalized["job_id"]

                if job_id:
                    all_jobs[job_id] = normalized

        except requests.RequestException as error:

            print(f"API error for {role}: {error}")

    return list(all_jobs.values())


if __name__ == "__main__":

    if not APP_ID or not APP_KEY:

        raise ValueError(
            "Adzuna credentials missing from .env file"
        )

    jobs = discover_jobs()

    output_dir = Path("output")
    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / "live_jobs.json"

    with open(output_file, "w", encoding="utf-8") as file:

        json.dump(
            jobs,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\n========== JOB DISCOVERY SUMMARY ==========")

    print("Total unique jobs:", len(jobs))

    print("Saved to:", output_file.resolve())