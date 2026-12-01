import json
from collections import Counter

from config import OUTPUT_DIR, load_config


FILTER = load_config()["filter"]

ACCEPTED_LOCATIONS = [loc.lower() for loc in FILTER["accepted_locations"]]
ROLE_KEYWORDS = [kw.lower() for kw in FILTER["role_keywords"]]
EXCLUDE_KEYWORDS = [kw.lower() for kw in FILTER["exclude_keywords"]]
EXCLUDE_COMPANIES = [c.lower() for c in FILTER["exclude_companies"]]


def rejection_reason(job):
    """Return why a job is rejected, or None if it should be kept."""

    if not job.get("role") or not job.get("company") or not job.get("application_url"):
        return "missing details"

    role = job["role"].lower()
    company = job["company"].lower()
    location = (job.get("location") or "").lower()
    description = (job.get("description") or "").lower()

    is_remote = FILTER["allow_remote"] and (
        "remote" in location or "remote" in role or "work from home" in description
    )

    if not is_remote and not any(loc in location for loc in ACCEPTED_LOCATIONS):
        return "location"

    if any(excluded in company for excluded in EXCLUDE_COMPANIES):
        return "excluded company"

    if any(excluded in role for excluded in EXCLUDE_KEYWORDS):
        return "excluded title keyword"

    if not any(keyword in role for keyword in ROLE_KEYWORDS):
        return "irrelevant role"

    return None


if __name__ == "__main__":

    with open(OUTPUT_DIR / "live_jobs.json", "r", encoding="utf-8") as file:
        jobs = json.load(file)

    reasons = Counter()
    unique_jobs = {}

    for job in jobs:
        reason = rejection_reason(job)
        if reason:
            reasons[reason] += 1
            continue
        # Same role re-posted by the same company under a new ID counts once
        key = (job["company"].strip().lower(), job["role"].strip().lower())
        if key in unique_jobs:
            reasons["duplicate posting"] += 1
        else:
            unique_jobs[key] = job

    final_jobs = list(unique_jobs.values())

    output_file = OUTPUT_DIR / "filtered_jobs.json"
    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(final_jobs, file, indent=4, ensure_ascii=False)

    print("\n========== FILTER SUMMARY ==========")
    print("Original jobs:", len(jobs))
    print("Kept:", len(final_jobs))
    for reason, count in reasons.most_common():
        print(f"  Removed ({reason}): {count}")
    print("Saved to:", output_file.resolve())
