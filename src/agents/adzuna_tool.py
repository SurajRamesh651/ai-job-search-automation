import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # make src/ importable

from config import load_config  # noqa: E402

import os  # noqa: E402

import requests  # noqa: E402
from crewai.tools import tool  # noqa: E402

SEARCH = load_config()["search"]

APP_ID = os.getenv("ADZUNA_APP_ID")
APP_KEY = os.getenv("ADZUNA_APP_KEY")


@tool("Adzuna Job Search")
def search_adzuna_jobs(role: str) -> str:
    """
    Search for job vacancies in the candidate's preferred location using Adzuna API.

    Input:
        role: Job title such as AI Engineer or Data Scientist.

    Returns:
        Job listings containing company, title, location,
        description and application URL.
    """

    if not APP_ID or not APP_KEY:
        return "Error: Adzuna API credentials are missing."

    url = f"https://api.adzuna.com/v1/api/jobs/{SEARCH['country']}/search/1"

    params = {
        "app_id": APP_ID,
        "app_key": APP_KEY,
        "results_per_page": 10,
        "what": role,
        "where": SEARCH["locations"][0],
        "content-type": "application/json"
    }

    try:
        response = requests.get(
            url,
            params=params,
            timeout=30
        )

        response.raise_for_status()

        data = response.json()

        jobs = data.get("results", [])

        if not jobs:
            return f"No jobs found for {role}."

        results = []

        for job in jobs:

            results.append({
                "job_id": job.get("id"),
                "company": job.get("company", {}).get("display_name"),
                "role": job.get("title"),
                "location": job.get("location", {}).get("display_name"),
                "description": job.get("description"),
                "application_url": job.get("redirect_url")
            })

        return str(results)

    except requests.RequestException as error:

        return f"Adzuna API error: {str(error)}"