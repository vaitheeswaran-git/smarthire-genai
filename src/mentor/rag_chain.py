from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from src.config import NOTES_DIR
from src.generate.prompts import MENTOR_PROMPT

def knowledge_docs(jobs):
    docs = [(f"Job: {row.title} at {row.company}", f"{row.title}: {row.description} Skills: {row.skills}") for row in jobs.itertuples()]
    for path in Path(NOTES_DIR).glob("*.txt"):
        docs.append((path.name, path.read_text(encoding="utf-8")))
    return docs

def retrieve(question, jobs, top_k=3):
    docs = knowledge_docs(jobs)
    matrix = TfidfVectorizer(stop_words="english").fit_transform([d[1] for d in docs] + [question])
    scores = cosine_similarity(matrix[-1], matrix[:-1]).ravel()
    best = scores.argsort()[::-1][:top_k]
    return [(docs[i][0], docs[i][1], float(scores[i])) for i in best if scores[i] > 0]

def answer(question, jobs):
    sources = retrieve(question, jobs)
    if not sources:
        return "I don't know based on the available career notes and job descriptions.", []
    context = "\n\n".join(f"[{name}] {body}" for name, body, _ in sources)
    from src.config import OPENAI_API_KEY, OPENAI_MODEL
    if OPENAI_API_KEY:
        try:
            from openai import OpenAI
            response = OpenAI(api_key=OPENAI_API_KEY).chat.completions.create(model=OPENAI_MODEL, temperature=0,
                messages=[{"role":"system","content":MENTOR_PROMPT},{"role":"user","content":f"CONTEXT:\n{context}\n\nQUESTION: {question}"}])
            return response.choices[0].message.content or "I don't know based on the available documents.", [s[0] for s in sources]
        except Exception:
            pass
    # Grounded fallback: show relevant source excerpts rather than generate unsupported claims.
    excerpts = [f"**{name}** — {body[:550].strip()}" for name, body, _ in sources]
    return "Here are the relevant excerpts from the available documents:\n\n" + "\n\n".join(excerpts), [s[0] for s in sources]
