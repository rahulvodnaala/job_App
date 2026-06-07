"""
pages/4_Job_Detail.py — Full job view: description, skills, apply, similar jobs.
"""
import sqlite3
import streamlit as st
from db import get_conn
from ai_engine.matcher import recommend
from utils import inject_css, render_sidebar

st.set_page_config(page_title="Job Detail — JobAI", page_icon="📋", layout="wide")

if not st.session_state.get("logged_in"): st.switch_page("app.py")

inject_css()
render_sidebar()

# ── Load job ──────────────────────────────────────────────────
job_id = st.session_state.get("selected_job_id")
if not job_id:
    st.warning("No job selected.")
    st.page_link("pages/2_Home.py", label="← Back to Home")
    st.stop()

conn = get_conn()
job  = conn.execute("SELECT * FROM jobs WHERE id=?", (job_id,)).fetchone()
if not job:
    st.error("Job not found.")
    st.stop()
job = dict(job)

# ── Breadcrumb ────────────────────────────────────────────────
if st.button("← Back to Feed"):
    st.switch_page("pages/2_Home.py")

st.markdown("<br>", unsafe_allow_html=True)

# ── Hero ──────────────────────────────────────────────────────
col_title, col_apply = st.columns([4, 1])
with col_title:
    st.title(job["title"])
    st.markdown(
        f"🏢 **{job['company']}** &nbsp;&nbsp;|&nbsp;&nbsp;"
        f"📍 {job['location']} &nbsp;&nbsp;|&nbsp;&nbsp;"
        f"🕐 {job['job_type']} &nbsp;&nbsp;|&nbsp;&nbsp;"
        f"💼 {job['experience']} &nbsp;&nbsp;|&nbsp;&nbsp;"
        f"💰 {job['salary']}"
    )
    st.caption(f"Posted: {job['posted_on']}")

with col_apply:
    st.markdown("<br><br>", unsafe_allow_html=True)
    # Check if already applied
    already = conn.execute(
        "SELECT 1 FROM applications WHERE user_id=? AND job_id=?",
        (st.session_state.user_id, job_id)
    ).fetchone()

    if already:
        st.success("✅ Applied!")
    else:
        if st.button("🚀 1-Click Apply", type="primary", use_container_width=True):
            try:
                conn.execute(
                    "INSERT INTO applications (user_id, job_id) VALUES (?,?)",
                    (st.session_state.user_id, job_id)
                )
                conn.commit()
                st.success("🎉 Application sent!")
                st.balloons()
                st.rerun()
            except sqlite3.IntegrityError:
                st.warning("Already applied.")

st.divider()

# ── Three tabs ────────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs(["📋 Job Description", "🛠️ Skills Required", "🏢 Company"])

with tab1:
    st.markdown(job["description"])

with tab2:
    skills = [s.strip() for s in job["skills"].split(",")]

    # Show skills in a 3-column grid
    col_a, col_b, col_c = st.columns(3)
    for i, skill in enumerate(skills):
        [col_a, col_b, col_c][i % 3].markdown(f"✔️ `{skill}`")

    # Resume skill overlap (if resume was uploaded)
    resume_text = st.session_state.get("resume_text", "")
    if resume_text:
        st.divider()
        matched  = [s for s in skills if s.lower() in resume_text.lower()]
        overlap  = int(len(matched) / len(skills) * 100) if skills else 0
        st.markdown(f"**📊 Your skill overlap with this role: {overlap}%**")
        st.progress(overlap / 100)
        if matched:
            st.caption("Skills you have: " + "  ·  ".join(matched))
        missing = [s for s in skills if s not in matched]
        if missing:
            st.caption("Skills to build: " + "  ·  ".join(missing[:5]))
    else:
        st.info("💡 Upload your resume on the **AI Resume Matcher** page to see your skill overlap here.")

with tab3:
    st.markdown(f"### 🏢 {job['company']}")
    st.markdown(f"📍 **Location:** {job['location']}")
    st.markdown(f"🕐 **Hiring for:** {job['title']} ({job['job_type']})")
    st.markdown("*Full company profile available in the live version of this platform.*")

st.divider()

# ── Similar Jobs ──────────────────────────────────────────────
st.subheader("🔗 Similar Jobs You Might Like")

other_jobs = [
    dict(j) for j in
    conn.execute("SELECT * FROM jobs WHERE id != ?", (job_id,)).fetchall()
]
similar = recommend(f"{job['title']} {job['skills']}", other_jobs, top_n=3)

sim_cols = st.columns(3)
for i, sim in enumerate(similar):
    with sim_cols[i]:
        with st.container(border=True):
            st.markdown(f"**{sim['title']}**")
            st.caption(f"{sim['company']}  ·  {sim['location']}")
            st.caption(f"💰 {sim['salary']}  ·  💼 {sim['experience']}")
            if st.button("View →", key=f"s_{sim['id']}", use_container_width=True):
                st.session_state.selected_job_id = sim["id"]
                st.rerun()

conn.close()
