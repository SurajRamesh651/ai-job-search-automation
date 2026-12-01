import os
import json

import requests

from config import OUTPUT_DIR, load_config


APP_ID = os.getenv("ADZUNA_APP_ID")
APP_KEY = os.getenv("ADZUNA_APP_KEY")

SEARCH = load_config()["search"]


def search_jobs(role, location):

    url = f"https://api.adzuna.com/v1/api/jobs/{SEARCH['country']}/search/1"

    params = {
        "app_id": APP_ID,
        "app_key": APP_KEY,
        "results_per_page": SEARCH["results_per_role"],
        "what": role,
        "where": location,
        "max_days_old": SEARCH["max_days_old"],
        "sort_by": "date",
        "content-type": "application/json"
    }

    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()
    return response.json()


def normalize_job(job, searched_role):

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
        "searched_role": searched_role,
        "source": "Adzuna"
    }


def discover_jobs():

    all_jobs = {}

    for location in SEARCH["locations"]:
        for role in SEARCH["roles"]:

            print(f"\nSearching for: {role} in {location}")

            try:
                jobs = search_jobs(role, location).get("results", [])
                print(f"Jobs found: {len(jobs)}")

                for job in jobs:
                    normalized = normalize_job(job, role)
                    if normalized["job_id"]:
                        all_jobs.setdefault(normalized["job_id"], normalized)

            except requests.RequestException as error:
                print(f"API error for {role}: {error}")

    return list(all_jobs.values())


if __name__ == "__main__":

    if not APP_ID or not APP_KEY:
        raise ValueError("Adzuna credentials missing from .env file")

    jobs = discover_jobs()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_file = OUTPUT_DIR / "live_jobs.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(jobs, file, indent=4, ensure_ascii=False)

    print("\n========== JOB DISCOVERY SUMMARY ==========")
    print("Total unique jobs:", len(jobs))
    print("Saved to:", output_file.resolve())
