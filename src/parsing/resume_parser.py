import json
import re
from src.config import OPENAI_API_KEY, OPENAI_MODEL

SKILL_BANK = ["Python", "SQL", "Excel", "Power BI", "Tableau", "JavaScript", "React", "HTML", "CSS", "FastAPI", "Docker", "Git", "Pandas", "scikit-learn", "Statistics", "Communication", "AWS", "Linux", "Figma", "Airflow"]

def parse_resume(text: str) -> dict:
    """Return a validated profile; use an LLM when configured, with a local fallback."""
    if OPENAI_API_KEY:
        try:
            from openai import OpenAI
            response = OpenAI(api_key=OPENAI_API_KEY).chat.completions.create(
                model=OPENAI_MODEL, response_format={"type": "json_object"}, temperature=0,
                messages=[{"role": "system", "content": "Extract only facts present in the resume. Return JSON with keys name, email, skills (array), experience (array), education (array), target_role. Use empty values when unknown."},
                          {"role": "user", "content": text[:16000]}])
            data = json.loads(response.choices[0].message.content or "{}")
            return validate_profile(data)
        except Exception:
            pass
    email = re.search(r"[\w.+-]+@[\w.-]+\.\w+", text)
    lines = [line.strip(" •\t") for line in text.splitlines() if line.strip()]
    skills = [s for s in SKILL_BANK if re.search(r"\b" + re.escape(s) + r"\b", text, re.I)]
    return validate_profile({"name": lines[0][:100] if lines else "", "email": email.group(0) if email else "", "skills": skills, "experience": [], "education": [], "target_role": ""})

def validate_profile(data: dict) -> dict:
    keys = {"name": "", "email": "", "skills": [], "experience": [], "education": [], "target_role": ""}
    clean = {key: data.get(key, default) for key, default in keys.items()}
    for key in ("name", "email", "target_role"):
        clean[key] = str(clean[key] or "")[:200]
    for key in ("skills", "experience", "education"):
        value = clean[key]
        clean[key] = [str(v)[:500] for v in value[:30]] if isinstance(value, list) else []
    return clean
