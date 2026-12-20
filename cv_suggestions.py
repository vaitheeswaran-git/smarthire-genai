from src.config import OPENAI_API_KEY, OPENAI_MODEL
from src.generate.prompts import CV_PROMPT

def suggest(resume_text: str, job_text: str) -> str:
    if OPENAI_API_KEY:
        try:
            from openai import OpenAI
            r = OpenAI(api_key=OPENAI_API_KEY).chat.completions.create(model=OPENAI_MODEL, temperature=0.2,
                messages=[{"role":"system","content":CV_PROMPT},{"role":"user","content":f"RESUME:\n{resume_text[:9000]}\n\nJOB:\n{job_text[:5000]}"}])
            return r.choices[0].message.content or "No suggestions returned."
        except Exception as exc:
            return f"LLM unavailable ({type(exc).__name__}). Add or check your API key.\n\n" + fallback(resume_text, job_text)
    return fallback(resume_text, job_text)

def fallback(resume_text, job_text):
    resume = resume_text.lower()
    terms = [w.strip(".,:;()") for w in job_text.lower().split() if len(w.strip(".,:;()")) > 4]
    missing = list(dict.fromkeys(w for w in terms if w not in resume))[:8]
    return "**Evidence-based suggestions**\n\n- Tailor the summary to the role and lead with your most relevant verified experience.\n- Add measurable outcomes only when you can substantiate them.\n- Consider addressing these job-description terms where they accurately match your background: " + (", ".join(missing) or "the listed responsibilities") + ".\n- Keep the layout readable and proofread dates, links, and contact details."
