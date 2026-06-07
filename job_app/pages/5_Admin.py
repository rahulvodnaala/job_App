"""
pages/5_Admin.py — Employer/Admin dashboard.
Gated to users with role='employer' only.
"""
import streamlit as st
import pandas as pd
from db import get_conn
from utils import inject_css, render_sidebar

st.set_page_config(page_title="Admin — JobAI", page_icon="⚙️", layout="wide")

if not st.session_state.get("logged_in"): st.switch_page("app.py")
if st.session_state.get("role") != "employer":
    st.error("🚫 Access denied. This page is for employers only.")
    st.info("Log in with `admin@demo.com` / `admin123` to access this page.")
    st.stop()

inject_css()
render_sidebar()

st.title("⚙️ Admin Dashboard")
st.markdown("Manage job listings and track applicants.")

conn = get_conn()

# ── Metrics ───────────────────────────────────────────────────
total_jobs  = conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]
total_users = conn.execute("SELECT COUNT(*) FROM users WHERE role='seeker'").fetchone()[0]
total_apps  = conn.execute("SELECT COUNT(*) FROM applications").fetchone()[0]

c1, c2, c3 = st.columns(3)
c1.metric("📋 Jobs in Database", total_jobs)
c2.metric("👥 Registered Seekers", total_users)
c3.metric("📨 Total Applications", total_apps)

st.divider()

# ── Post new job ──────────────────────────────────────────────
with st.expander("➕ Post a New Job Listing", expanded=False):
    with st.form("post_job_form"):
        r1c1, r1c2 = st.columns(2)
        title      = r1c1.text_input("Job Title *")
        company    = r1c2.text_input("Company Name *")
        r2c1, r2c2 = st.columns(2)
        location   = r2c1.text_input("Location *")
        job_type   = r2c2.selectbox("Job Type", ["Full-time", "Part-time", "Contract", "Remote"])
        r3c1, r3c2 = st.columns(2)
        experience = r3c1.text_input("Experience Required", placeholder="e.g. 1-3 Years")
        salary     = r3c2.text_input("Salary Range",        placeholder="e.g. ₹8-14 LPA")
        description = st.text_area("Job Description *", height=120)
        skills      = st.text_area(
            "Required Skills * (comma-separated)", height=70,
            placeholder="Python, Machine Learning, SQL, Docker"
        )
        posted = st.form_submit_button("📤 Publish Job", use_container_width=True)

    if posted:
        if not all([title, company, location, description, skills]):
            st.error("Please fill all required (*) fields.")
        else:
            conn.execute(
                "INSERT INTO jobs (title,company,location,job_type,experience,salary,description,skills) VALUES (?,?,?,?,?,?,?,?)",
                (title, company, location, job_type, experience, salary, description, skills)
            )
            conn.commit()
            st.success(f"✅ '{title}' published successfully!")
            st.rerun()

st.divider()

# ── Job listings table ────────────────────────────────────────
st.subheader("📋 All Job Listings")
jobs_df = pd.read_sql(
    "SELECT id, title, company, location, job_type, salary, posted_on FROM jobs ORDER BY posted_on DESC",
    conn
)
st.dataframe(jobs_df, use_container_width=True, hide_index=True)

st.divider()

# ── Applications tracker ──────────────────────────────────────
st.subheader("📨 Applications Received")
apps_df = pd.read_sql("""
    SELECT
        u.name        AS Applicant,
        u.email       AS Email,
        j.title       AS "Job Title",
        j.company     AS Company,
        a.applied_at  AS "Applied At"
    FROM applications a
    JOIN users u ON u.id = a.user_id
    JOIN jobs  j ON j.id = a.job_id
    ORDER BY a.applied_at DESC
""", conn)

if apps_df.empty:
    st.info("No applications yet. Share the platform with job seekers!")
else:
    st.dataframe(apps_df, use_container_width=True, hide_index=True)
    st.markdown("**Applications by Job:**")
    chart = apps_df["Job Title"].value_counts().rename_axis("Job").reset_index(name="Applications")
    st.bar_chart(chart.set_index("Job"))

conn.close()
