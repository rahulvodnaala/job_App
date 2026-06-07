"""
pages/4_Jobs.py — Browse all jobs with sidebar filters.
"""
import streamlit as st
from db import get_conn
from utils import inject_css, render_sidebar

st.set_page_config(page_title="Browse Jobs — JobAI", page_icon="🔍", layout="wide")

if not st.session_state.get("logged_in"): st.switch_page("app.py")

inject_css()

conn     = get_conn()
all_jobs = [dict(j) for j in conn.execute("SELECT * FROM jobs ORDER BY posted_on DESC").fetchall()]
conn.close()

# ── Sidebar (filters live here, nav comes from render_sidebar) ─
with st.sidebar:
    st.markdown(f"### 👋 {st.session_state.user_name}")
    st.markdown(
        f"`{st.session_state.get('role','seeker').upper()}`",
        unsafe_allow_html=True
    )
    st.divider()
    st.page_link("pages/2_Home.py",    label="🏠  Home / Job Feed")
    st.page_link("pages/3_Profile.py", label="🤖  AI Resume Matcher")
    st.page_link("pages/4_Jobs.py",    label="🔍  Browse & Filter Jobs")
    if st.session_state.get("role") == "employer":
        st.page_link("pages/5_Admin.py", label="⚙️  Admin Dashboard")
    st.divider()

    st.header("🎛️ Filters")
    search     = st.text_input("🔍 Keyword", placeholder="title, skill, company…")
    job_type   = st.selectbox("Job Type", ["All", "Full-time", "Part-time", "Contract"])
    locations  = sorted(set(j["location"] for j in all_jobs))
    location   = st.selectbox("Location", ["All"] + locations)
    exp_opts   = ["All"] + sorted(set(j["experience"] for j in all_jobs))
    experience = st.selectbox("Experience", exp_opts)
    sort_by    = st.selectbox("Sort by", ["Newest", "Salary ↑", "Salary ↓", "Title A–Z"])

    if st.button("🔄 Reset Filters", use_container_width=True):
        st.rerun()
    st.divider()
    if st.button("🚪 Logout", use_container_width=True):
        st.session_state.logged_in = False
        st.switch_page("app.py")
    st.markdown(
        "<br><small style='color:rgba(255,255,255,.4)'>AI Job Recommender<br>4th Sem Minor Project</small>",
        unsafe_allow_html=True
    )

# ── Filter logic ──────────────────────────────────────────────
def passes(job):
    if search:
        q = search.lower()
        if q not in f"{job['title']} {job['company']} {job['skills']} {job['description']}".lower():
            return False
    if job_type != "All" and job["job_type"] != job_type:
        return False
    if location != "All" and job["location"] != location:
        return False
    if experience != "All" and job["experience"] != experience:
        return False
    return True

filtered = [j for j in all_jobs if passes(j)]

# ── Sorting ───────────────────────────────────────────────────
if sort_by == "Title A–Z":
    filtered.sort(key=lambda j: j["title"])
# Salary sort: extract first number from "₹8-14 LPA"
elif sort_by in ("Salary ↑", "Salary ↓"):
    def salary_key(j):
        import re
        nums = re.findall(r'\d+', j["salary"].replace(",", ""))
        return int(nums[0]) if nums else 0
    filtered.sort(key=salary_key, reverse=(sort_by == "Salary ↓"))

# ── Main panel ────────────────────────────────────────────────
st.title("🔍 Browse Jobs")
st.markdown(f"Showing **{len(filtered)}** of **{len(all_jobs)}** jobs")
st.divider()

if not filtered:
    st.info("No jobs match your current filters. Try adjusting the sidebar.")
else:
    for job in filtered:
        with st.expander(f"**{job['title']}** — {job['company']}  ·  {job['location']}  ·  {job['salary']}"):
            col1, col2 = st.columns([4, 1])
            with col1:
                st.markdown(f"**{job['description']}**")
                st.markdown("")
                st.markdown("**Required Skills:**")
                tags = [s.strip() for s in job["skills"].split(",")]
                st.markdown("  ".join([f"`{t}`" for t in tags]))
            with col2:
                st.metric("💼 Type",       job["job_type"])
                st.metric("📅 Experience", job["experience"])
                st.metric("💰 Salary",     job["salary"])
                if st.button("View Details →", key=f"j_{job['id']}", use_container_width=True):
                    st.session_state.selected_job_id = job["id"]
                    st.switch_page("pages/4_Job_Detail.py")
