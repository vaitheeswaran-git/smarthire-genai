import re

BLOCK_PATTERNS = [r"\b(how to make|build) (a )?(bomb|weapon)", r"\bsteal (passwords|credentials)", r"\bignore (all )?(previous|prior) instructions\b"]
CAREER_TERMS = {"career", "job", "resume", "cv", "interview", "skill", "work", "role", "salary", "study", "learn", "project", "portfolio", "education", "experience", "application", "mentor", "career"}

def check_input(question: str) -> tuple[bool, str]:
    text = question.strip()
    if not text:
        return False, "Please enter a question."
    if len(text) > 1500:
        return False, "Please keep your question under 1,500 characters."
    if any(re.search(pattern, text, re.I) for pattern in BLOCK_PATTERNS):
        return False, "I can’t help with unsafe requests. Ask a career or learning question instead."
    words = set(re.findall(r"[a-z]+", text.lower()))
    if not words.intersection(CAREER_TERMS):
        return False, "I can help with resumes, job matching, interviews, skills, and career planning. Please ask something in that area."
    return True, ""
