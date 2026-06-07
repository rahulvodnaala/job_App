"""
app.py — Entry point / Login page.
Run with: streamlit run app.py
"""
import hashlib, sqlite3
import streamlit as st
from db import get_conn
from setup_db import setup as init_db

st.set_page_config(
    page_title="JobAI — Find Your Dream Job",
    page_icon="💼",
    layout="centered",
)

# ── Custom CSS ────────────────────────────────────────────────
st.markdown("""
<style>
#MainMenu, footer, [data-testid="stDecoration"] { display: none !important; }
input { border-radius: 8px !important; }
.stButton > button {
    background: #2563EB !important; color: #fff !important;
    border: none !important; border-radius: 8px !important;
    font-weight: 600 !important; padding: 10px !important;
}
.stButton > button:hover { background: #1D4ED8 !important; }
</style>
""", unsafe_allow_html=True)

# ── Ensure DB exists ──────────────────────────────────────────
init_db()

# ── Session defaults ──────────────────────────────────────────
for key, val in [("logged_in", False), ("user_id", None), ("user_name", ""),
                  ("role", "seeker"), ("selected_job_id", None), ("resume_text", "")]:
    if key not in st.session_state:
        st.session_state[key] = val

if st.session_state.logged_in:
    st.switch_page("pages/2_Home.py")

def hash_pw(pw): return hashlib.sha256(pw.encode()).hexdigest()

# ── Page header ───────────────────────────────────────────────
st.markdown("## 💼 JobAI")
st.markdown("*Your AI-powered job recommendation platform — 100% offline*")
st.divider()

tab_login, tab_signup = st.tabs(["🔐 Login", "📝 Sign Up"])

# ── Login ─────────────────────────────────────────────────────
with tab_login:
    st.info("**Demo** → Seeker: `seeker@demo.com` / `seeker123` &nbsp;|&nbsp; Admin: `admin@demo.com` / `admin123`")
    with st.form("login_form"):
        email    = st.text_input("📧 Email address")
        password = st.text_input("🔑 Password", type="password")
        if st.form_submit_button("Login →", use_container_width=True):
            conn = get_conn()
            user = conn.execute(
                "SELECT * FROM users WHERE email=? AND password_hash=?",
                (email.strip(), hash_pw(password))
            ).fetchone()
            conn.close()
            if user:
                st.session_state.update(logged_in=True, user_id=user["id"],
                                        user_name=user["name"], role=user["role"])
                st.switch_page("pages/2_Home.py")
            else:
                st.error("❌ Invalid email or password.")

# ── Sign Up ───────────────────────────────────────────────────
with tab_signup:
    with st.form("signup_form"):
        new_name    = st.text_input("👤 Full Name")
        new_email   = st.text_input("📧 Email")
        new_role    = st.selectbox("I am a", ["Job Seeker", "Employer"])
        new_pw      = st.text_input("🔑 Password", type="password")
        new_confirm = st.text_input("🔑 Confirm Password", type="password")
        if st.form_submit_button("Create Account →", use_container_width=True):
            if not all([new_name, new_email, new_pw]):
                st.error("Please fill in all fields.")
            elif new_pw != new_confirm:
                st.error("Passwords do not match.")
            else:
                role_val = "seeker" if new_role == "Job Seeker" else "employer"
                try:
                    conn = get_conn()
                    conn.execute(
                        "INSERT INTO users (name,email,password_hash,role) VALUES (?,?,?,?)",
                        (new_name.strip(), new_email.strip(), hash_pw(new_pw), role_val)
                    )
                    conn.commit(); conn.close()
                    st.success("✅ Account created! Please log in.")
                except sqlite3.IntegrityError:
                    st.error("An account with that email already exists.")
