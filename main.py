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

def run_script(script):

    script_path = ROOT / script

    print("\n" + "=" * 60)
    print(f"RUNNING: {script}")
    print("=" * 60)

    result = subprocess.run(
        [sys.executable, str(script_path)],
        cwd=ROOT
    )

    if result.returncode != 0:
        print(f"\nERROR: {script} failed.")
        sys.exit(result.returncode)

    print(f"\nCOMPLETED: {script}")


def main():

    print("\nAI JOB SEARCH AUTOMATION STARTED")

    for script in pipeline:
        run_script(script)

    print("\n" + "=" * 60)
    print("ALL PIPELINE STEPS COMPLETED SUCCESSFULLY!")
    print("=" * 60)

    print("\nCheck the output folder for:")
    print("- Candidate profile")
    print("- Live job listings")
    print("- Job recommendations")
    print("- Tailored resume")
    print("- Cover letter")
    print("- Application tracker")


if __name__ == "__main__":
    main()