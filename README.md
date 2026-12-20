# SmartHire GenAI

A local-first resume matching and AI career mentor demo. It parses PDF/DOCX/TXT resumes, extracts a structured profile, ranks a small job corpus by semantic similarity, suggests targeted CV improvements, and answers career questions from the bundled career notes and job descriptions.

## Quick start

```bash
py -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app/streamlit_app.py
```

The app works without an API key using local extraction, TF-IDF matching, and extractive grounded answers. For LLM parsing, CV suggestions, and mentor answers, copy `.env.example` to `.env` and set `OPENAI_API_KEY`. Never commit `.env`.

## Deploy online with Streamlit Community Cloud

1. Create a GitHub repository and upload this project folder's contents. Keep `.env` and `.venv` out of GitHub; `.gitignore` already excludes them.
2. Open [Streamlit Community Cloud](https://share.streamlit.io/) and connect your GitHub account.
3. Create an app using your repository, its default branch, and `app/streamlit_app.py` as the entrypoint.
4. In Advanced settings, choose Python 3.12. Add secrets as TOML, for example:

   ```toml
   OPENAI_API_KEY = "your-key"
   OPENAI_MODEL = "gpt-4o-mini"
   ```

5. Deploy. Community Cloud gives the app a shareable `streamlit.app` address. The app can also run without the API key, with simpler local fallback behavior.

Treat a shared app as accessible to other people. Keep API credentials in Community Cloud secrets, never in GitHub, and use a test resume when evaluating the demo.

## Project map

- `app/streamlit_app.py` — portal and upload/chat flow
- `src/parsing/` — document loading and structured profile parsing
- `src/search/` — TF-IDF job ranking for the starter demo
- `src/generate/` — prompt library and CV suggestions
- `src/mentor/` — document-grounded career mentor
- `src/safety/` — input and output guardrails
- `data/jobs/jobs.csv`, `data/career_notes/` — demo knowledge base
- `reports/` — evaluation and project report starter

## Scope and limitations

The bundled jobs are illustrative synthetic examples, not live vacancies. Matching is advisory and can miss context; review every result. The current starter uses TF-IDF ranking rather than embeddings and FAISS. The mentor only uses retrieved local documents and should say when evidence is missing. This educational demo is not a hiring decision tool. No uploaded resume is saved by the app.

## Evaluation

See `reports/answer_quality.md` for a small repeatable test plan and reporting table. Record retrieval hit rate, answer correctness/grounding/helpfulness, prompt comparison, and abstention behavior after running the app.
