"""Loads personal preferences from config/preferences.yaml.

Every pipeline script imports from here, so changing your target roles,
location, scoring or LLM model only requires editing the YAML file.
"""

import os
from functools import lru_cache
from pathlib import Path

import yaml
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
CONFIG_FILE = ROOT / "config" / "preferences.yaml"
OUTPUT_DIR = ROOT / "output"

load_dotenv(ROOT / ".env")


DEFAULTS = {
    "resume_path": "data/resume.pdf",
    "search": {
        "country": "in",
        "locations": ["Bangalore"],
        "roles": ["AI Engineer", "Data Scientist"],
        "results_per_role": 20,
        "max_days_old": 30,
    },
    "filter": {
        "accepted_locations": ["bangalore", "bengaluru"],
        "allow_remote": True,
        "role_keywords": ["ai engineer", "data scientist"],
        "exclude_keywords": [],
        "exclude_companies": [],
    },
    "scoring": {
        "preferred_role_bonus": 0,
        "preferred_roles": [],
        "wanted_skills": [],
        "wanted_skill_bonus": 0,
    },
    "applications": {
        "top_n": 1,
        "min_score": 0,
        "tone": "professional and natural",
        "cover_letter_words": [250, 350],
        "highlights": [],
    },
    "llm": {
        "model": "openrouter/openrouter/free",
        "base_url": "https://openrouter.ai/api/v1",
    },
}


def _merge(base, override):
    result = dict(base)
    for key, value in (override or {}).items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = _merge(result[key], value)
        else:
            result[key] = value
    return result


@lru_cache(maxsize=1)
def load_config():
    data = {}
    if CONFIG_FILE.exists():
        with open(CONFIG_FILE, "r", encoding="utf-8") as file:
            data = yaml.safe_load(file) or {}
    return _merge(DEFAULTS, data)


def get_llm():
    """Return a CrewAI LLM configured from preferences + .env."""
    from crewai import LLM

    cfg = load_config()["llm"]
    return LLM(
        model=cfg["model"],
        api_key=os.getenv("OPENROUTER_API_KEY"),
        base_url=cfg["base_url"],
    )


def resume_path():
    return ROOT / load_config()["resume_path"]


def safe_filename(text):
    return "".join(c if c.isalnum() else "_" for c in (text or "unknown")).strip("_")
