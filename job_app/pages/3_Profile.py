"""
pages/3_Profile.py — AI Resume Matcher.
Upload a PDF resume → extract text → TF-IDF cosine similarity → top-5 matches.
"""
import streamlit as st
from db import get_conn
from ai_engine.pdf_parser import extract_text
from ai_engine.matcher import recommend
from utils import inject_css, render_sidebar

st.set_page_config(page_title="AI Matcher — JobAI", page_icon="🤖", layout="wide")

if not st.session_state.get("logged_in"): st.switch_page("app.py")

inject_css()
render_sidebar()

# ── Header ────────────────────────────────────────────────────
st.title("🤖 AI Resume Matcher")
st.markdown(
    "Upload your resume and our AI engine instantly finds your **best matching jobs** "
    "using **TF-IDF vectorisation** and **cosine similarity**."
)
st.divider()

# ── Upload section ────────────────────────────────────────────
uploaded = st.file_uploader("📄 Upload your Resume (PDF only)", type=["pdf"])

if uploaded:
    with st.spinner("🔍 Extracting text from your resume…"):
        resume_text = extract_text(uploaded)

    if not resume_text.strip():
        st.error("Could not extract text from this PDF. Please try a text-based PDF (not a scanned image).")
        st.stop()

    st.session_state.resume_text = resume_text   # persist for Job Detail overlap view

    col1, col2 = st.columns([3, 1])
    col1.success(f"✅ Resume parsed successfully! Extracted **{len(resume_text.split())} words**.")
    with col2:
        with st.expander("📝 View raw text"):
            st.text(resume_text[:1200] + ("…" if len(resume_text) > 1200 else ""))

    st.divider()

    # ── Run AI engine ─────────────────────────────────────────
    conn = get_conn()
    all_jobs = [dict(j) for j in conn.execute("SELECT * FROM jobs").fetchall()]
    conn.close()

    with st.spinner("🤖 Running AI matching engine…"):
        matches = recommend(resume_text, all_jobs, top_n=5)

    if not matches:
        st.warning("No matches found. Ensure your resume contains recognisable skills.")
        st.stop()

    st.subheader("🎯 Top Job Matches for You")
    st.caption("Ranked by cosine similarity score between your resume and each job's skills + description.")
    st.divider()

    # ── Result cards ──────────────────────────────────────────
    for rank, job in enumerate(matches, 1):
        score = job["score"]
        if score >= 55:
            colour, badge = "#16A34A", "🟢 Strong Match"
        elif score >= 30:
            colour, badge = "#D97706", "🟡 Good Match"
        else:
            colour, badge = "#DC2626", "🔴 Partial Match"

        with st.container(border=True):
            left, right = st.columns([5, 1])
            with left:
                st.markdown(
                    f"<span style='color:#94A3B8;font-size:0.85rem'>MATCH #{rank}</span><br>"
                    f"<span style='font-size:1.2rem;font-weight:700;color:#1E3A5F'>{job['title']}</span>"
                    f"  &nbsp;<span style='color:#64748B'>@ {job['company']}</span>",
                    unsafe_allow_html=True
                )
                st.caption(f"📍 {job['location']}  ·  💰 {job['salary']}  ·  💼 {job['experience']}")

                # Score bar
                st.markdown(
                    f"<b style='color:{colour}'>{badge} — {score}%</b>",
                    unsafe_allow_html=True
                )
                st.progress(score / 100)

                # Matched skill keywords
                resume_lower = resume_text.lower()
                matched_skills = [
                    s.strip() for s in job["skills"].split(",")
                    if s.strip().lower() in resume_lower
                ]
                if matched_skills:
                    st.caption("🔑 Matched skills: " + "  ·  ".join(matched_skills[:10]))

            with right:
                st.markdown("<br><br>", unsafe_allow_html=True)
                if st.button("View & Apply →", key=f"m_{job['id']}", use_container_width=True):
                    st.session_state.selected_job_id = job["id"]
                    st.switch_page("pages/4_Job_Detail.py")

else:
    # ── Empty state ───────────────────────────────────────────
    st.info("👆 Upload a PDF resume above to see your personalised job recommendations.")

    col1, col2, col3 = st.columns(3)
    with col1:
        with st.container(border=True):
            st.markdown("#### 📄 Step 1: Upload")
            st.markdown("Upload any PDF resume. We support complex layouts and multi-page documents.")
    with col2:
        with st.container(border=True):
            st.markdown("#### 🔬 Step 2: AI Analysis")
            st.markdown("Our NLP engine extracts text, removes stop-words, and builds a TF-IDF vector.")
    with col3:
        with st.container(border=True):
            st.markdown("#### 🎯 Step 3: Matches")
            st.markdown("Cosine similarity ranks every job in our database. Top 5 shown with % score.")
