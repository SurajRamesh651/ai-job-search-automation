import subprocess
import sys
from pathlib import Path

# Project root directory
ROOT = Path(__file__).resolve().parent

# Scripts to execute in order
pipeline = [
    "src/resume_analyser.py",
    "src/job_discovery.py",
    "src/job_filter.py",
    "src/evidence_scorer.py",
    "src/job_recommender.py",
    "src/resume_tailor.py",
    "src/cover_letter_generator.py",
    "src/application_tracker.py"
]

def run_script(script, extra_args=()):

    script_path = ROOT / script

    print("\n" + "=" * 60)
    print(f"RUNNING: {script}")
    print("=" * 60)

    result = subprocess.run(
        [sys.executable, str(script_path), *extra_args],
        cwd=ROOT
    )

    if result.returncode != 0:
        print(f"\nERROR: {script} failed.")
        sys.exit(result.returncode)

    print(f"\nCOMPLETED: {script}")


def main():

    print("\nAI JOB SEARCH AUTOMATION STARTED")

    # `python main.py --force` re-analyses the resume even if it hasn't changed
    force = ["--force"] if "--force" in sys.argv else []

    for script in pipeline:
        run_script(script, force if script.endswith("resume_analyser.py") else ())

    print("\n" + "=" * 60)
    print("ALL PIPELINE STEPS COMPLETED SUCCESSFULLY!")
    print("=" * 60)

    print("\nCheck the output folder for:")
    print("- candidate_profile.json        your parsed resume")
    print("- evidence_scored_jobs.json     every job, ranked for you")
    print("- job_recommendations.txt       APPLY / CONSIDER / SKIP report")
    print("- applications/                 tailored resume + cover letter per top job")
    print("- application_tracker.csv       track your applications")
    print("\nTweak roles, location, scoring and tone in config/preferences.yaml")


if __name__ == "__main__":
    main()