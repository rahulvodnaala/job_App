"""
pages/2_Home.py — Job Feed home page.
"""
import streamlit as st
from db import get_conn
from utils import inject_css, render_sidebar

st.set_page_config(page_title="Home — JobAI", page_icon="🏠", layout="wide")

if not st.session_state.get("logged_in"): st.switch_page("app.py")

inject_css()
render_sidebar()

# ── Header ────────────────────────────────────────────────────
st.title("🏠 Job Feed")
st.markdown("Discover opportunities matched to your skills.")

conn = get_conn()

# ── Metrics ───────────────────────────────────────────────────
total_jobs      = conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]
total_companies = conn.execute("SELECT COUNT(DISTINCT company) FROM jobs").fetchone()[0]
total_applied   = conn.execute(
    "SELECT COUNT(*) FROM applications WHERE user_id=?",
    (st.session_state.user_id,)
).fetchone()[0]
total_seekers   = conn.execute("SELECT COUNT(*) FROM users WHERE role='seeker'").fetchone()[0]

c1, c2, c3, c4 = st.columns(4)
c1.metric("📋 Open Positions",   total_jobs)
c2.metric("🏢 Companies Hiring", total_companies)
c3.metric("👥 Registered Seekers", total_seekers)
c4.metric("✅ My Applications",  total_applied)

st.divider()

# ── Search bar ────────────────────────────────────────────────
search = st.text_input(
    "🔍 Search jobs, companies, or skills...",
    placeholder="e.g. Python Developer, Infosys, Machine Learning"
)

# ── Category pills ────────────────────────────────────────────
st.markdown("**Quick filters:**")
if "category" not in st.session_state:
    st.session_state.category = "All"

cats  = ["All", "AI/ML", "Data Science", "Web Dev", "DevOps", "Remote"]
cols  = st.columns(len(cats))
for i, label in enumerate(cats):
    is_active = st.session_state.category == label
    btn_label = f"**{label}**" if is_active else label
    if cols[i].button(btn_label, key=f"cat_{label}", use_container_width=True):
        st.session_state.category = label
        st.rerun()

cat = st.session_state.category
st.divider()

# ── Fetch & filter ────────────────────────────────────────────
all_jobs = conn.execute("SELECT * FROM jobs ORDER BY posted_on DESC").fetchall()

CATEGORY_KEYWORDS = {
    "AI/ML":        ["Machine Learning","Deep Learning","NLP","AI","TensorFlow","PyTorch","scikit","LLM","Computer Vision"],
    "Data Science": ["Data Science","Data Engineer","SQL","Analytics","ETL","Spark","BI","Tableau","Pandas"],
    "Web Dev":      ["React","JavaScript","Django","Flask","HTML","CSS","Node","TypeScript","Frontend","Backend"],
    "DevOps":       ["Docker","Kubernetes","AWS","CI/CD","Terraform","Cloud","DevOps","Linux","Bash"],
    "Remote":       [],   # handled by location field
}

def matches_filter(job):
    if search:
        q = search.lower()
        if q not in f"{job['title']} {job['company']} {job['skills']} {job['location']}".lower():
            return False
    if cat != "All":
        if cat == "Remote":
            return "Remote" in job["location"]
        keywords = CATEGORY_KEYWORDS.get(cat, [])
        if not any(k.lower() in job["skills"].lower() for k in keywords):
            return False
    return True

filtered = [j for j in all_jobs if matches_filter(j)]
st.markdown(f"**{len(filtered)} job{'s' if len(filtered) != 1 else ''} found** — `{cat}`")

# ── Job cards ─────────────────────────────────────────────────
if not filtered:
    st.info("No jobs match your search. Try a different keyword or category.")
else:
    for job in filtered:
        with st.container(border=True):
            left, right = st.columns([5, 1])
            with left:
                st.markdown(f"### {job['title']}")
                st.markdown(
                    f"🏢 **{job['company']}** &nbsp;&nbsp;|&nbsp;&nbsp;"
                    f"📍 {job['location']} &nbsp;&nbsp;|&nbsp;&nbsp;"
                    f"🕐 {job['job_type']}"
                )
                st.caption(f"💼 Experience: {job['experience']}  &nbsp;·&nbsp;  💰 {job['salary']}")
                st.markdown(job["description"][:180] + "…")
                # Skill tags — show first 7
                tags = [s.strip() for s in job["skills"].split(",")][:7]
                st.markdown("  ".join([f"`{t}`" for t in tags]))
            with right:
                st.markdown("<br>", unsafe_allow_html=True)
                if st.button("View →", key=f"h_{job['id']}", use_container_width=True):
                    st.session_state.selected_job_id = job["id"]
                    st.switch_page("pages/4_Job_Detail.py")

conn.close()
