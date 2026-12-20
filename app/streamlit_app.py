import json
import tempfile
from pathlib import Path
import streamlit as st
from src.parsing.loader import load_document
from src.parsing.resume_parser import parse_resume
from src.search.job_search import load_jobs, rank_jobs
from src.generate.cv_suggestions import suggest
from src.mentor.rag_chain import answer
from src.safety.guardrails import check_input

st.set_page_config(page_title="SmartHire GenAI", page_icon="✦", layout="wide")
st.title("✦ SmartHire GenAI")
st.caption("Resume insights · semantic job matches · a career mentor grounded in local documents")
jobs = load_jobs()

with st.sidebar:
    st.header("Your resume")
    upload = st.file_uploader("Upload PDF, DOCX, or TXT", type=["pdf", "docx", "txt"])
    st.caption("Your uploaded file is processed in memory and is not saved by this app.")
    if st.button("Use demo profile"):
        st.session_state.profile = {"name":"Demo Candidate","email":"","skills":["Python","SQL","Pandas","Excel"],"experience":["Completed coursework and personal data projects"],"education":[],"target_role":"Data Analyst"}
        st.session_state.resume_text = "Python SQL pandas Excel personal data projects"

if upload:
    suffix = Path(upload.name).suffix.lower()
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        tmp.write(upload.getvalue())
        tmp_path = tmp.name
    try:
        st.session_state.resume_text = load_document(tmp_path)
        st.session_state.profile = parse_resume(st.session_state.resume_text)
    except Exception as exc:
        st.error(f"Could not read this document: {exc}")
    finally:
        Path(tmp_path).unlink(missing_ok=True)

profile = st.session_state.get("profile")
tab_profile, tab_jobs, tab_cv, tab_mentor = st.tabs(["Profile", "Job matches", "CV suggestions", "Career mentor"])
with tab_profile:
    if profile:
        st.subheader(profile.get("name") or "Parsed profile")
        a, b = st.columns(2)
        a.write("**Email:** " + (profile.get("email") or "Not found"))
        a.write("**Target role:** " + (profile.get("target_role") or "Not specified"))
        b.write("**Skills:** " + (", ".join(profile.get("skills", [])) or "None detected"))
        st.write("**Experience**", profile.get("experience") or ["No experience entries detected"])
        st.write("**Education**", profile.get("education") or ["No education entries detected"])
        st.download_button("Download parsed profile JSON", json.dumps(profile, indent=2), "parsed_profile.json", "application/json")
    else:
        st.info("Upload a resume or select the demo profile in the sidebar to begin.")

with tab_jobs:
    if profile:
        matches = rank_jobs(profile, jobs)
        if matches.empty:
            st.info("Add skills or a target role to your profile to see matches.")
        for row in matches.itertuples():
            with st.container(border=True):
                st.subheader(row.title + " · " + row.company)
                st.caption(f"{row.location} · similarity {row.score:.0%}")
                st.write(row.description)
                st.write("**Skills:** " + row.skills.replace(";", ", "))
    else:
        st.info("Upload a resume or select the demo profile first.")

with tab_cv:
    if profile:
        titles = jobs["title"].tolist()
        title = st.selectbox("Choose a target role", titles)
        job = jobs[jobs.title == title].iloc[0]
        if st.button("Generate suggestions", type="primary"):
            st.markdown(suggest(st.session_state.get("resume_text", json.dumps(profile)), job["description"] + " Skills: " + job["skills"]))
    else:
        st.info("Upload a resume or select the demo profile first.")

with tab_mentor:
    st.caption("Answers use the bundled career notes and job descriptions. Unsupported questions are declined.")
    if "chat" not in st.session_state:
        st.session_state.chat = []
    for item in st.session_state.chat:
        with st.chat_message(item["role"]):
            st.markdown(item["content"])
    question = st.chat_input("Ask about skills, interviews, or career paths")
    if question:
        allowed, reason = check_input(question)
        st.session_state.chat.append({"role":"user", "content":question})
        with st.chat_message("user"):
            st.markdown(question)
        with st.chat_message("assistant"):
            if allowed:
                reply, sources = answer(question, jobs)
                st.markdown(reply)
                if sources:
                    st.caption("Sources: " + ", ".join(sources))
            else:
                reply = reason
                st.markdown(reply)
        st.session_state.chat.append({"role":"assistant", "content":reply})
