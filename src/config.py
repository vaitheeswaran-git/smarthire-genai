from pathlib import Path
import os
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
try:
    import streamlit as st
    _secrets = st.secrets
except Exception:
    _secrets = {}

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "") or _secrets.get("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "") or _secrets.get("OPENAI_MODEL", "gpt-4o-mini")
JOBS_PATH = ROOT / "data" / "jobs" / "jobs.csv"
NOTES_DIR = ROOT / "data" / "career_notes"
