import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from src.config import JOBS_PATH

def load_jobs():
    jobs = pd.read_csv(JOBS_PATH).fillna("")
    jobs["search_text"] = jobs["title"] + ". " + jobs["description"] + ". Skills: " + jobs["skills"].str.replace(";", ", ")
    return jobs

def rank_jobs(profile: dict, jobs=None, top_k=5):
    jobs = jobs if jobs is not None else load_jobs()
    query = " ".join([profile.get("target_role", ""), " ".join(profile.get("skills", [])), " ".join(profile.get("experience", []))]).strip()
    if not query:
        return jobs.head(0).assign(score=[])
    docs = jobs["search_text"].tolist() + [query]
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    matrix = vectorizer.fit_transform(docs)
    scores = cosine_similarity(matrix[-1], matrix[:-1]).ravel()
    result = jobs.copy()
    result["score"] = scores
    return result.sort_values("score", ascending=False).head(top_k)
