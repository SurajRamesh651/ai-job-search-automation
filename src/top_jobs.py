"""Selects which jobs get tailored application materials."""

import json

from config import OUTPUT_DIR, load_config


def select_top_jobs():
    """Return [(scored_job, full_job_details)] for the top N jobs above min_score."""

    apps = load_config()["applications"]

    with open(OUTPUT_DIR / "evidence_scored_jobs.json", "r", encoding="utf-8") as file:
        scored_jobs = json.load(file)

    with open(OUTPUT_DIR / "filtered_jobs.json", "r", encoding="utf-8") as file:
        details = {job.get("job_id"): job for job in json.load(file)}

    selected = []
    for job in scored_jobs:
        if len(selected) >= apps["top_n"]:
            break
        if job.get("match_score", 0) < apps["min_score"]:
            continue
        if job.get("job_id") in details:
            selected.append((job, details[job["job_id"]]))

    if not selected:
        print(f"No jobs scored at least {apps['min_score']}% - "
              "lower applications.min_score in config/preferences.yaml.")

    return selected
