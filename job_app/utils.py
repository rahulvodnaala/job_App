"""
utils.py — Shared UI helpers imported by every page.

Provides:
    inject_css()   — Injects global custom CSS once per page load.
    render_sidebar() — Draws the consistent left-nav + logout button.
"""
import streamlit as st


# ─────────────────────────────────────────────────────────────
# CSS — injected via st.markdown so no CDN is needed.
# All fonts are system fonts (also offline-safe).
# ─────────────────────────────────────────────────────────────
_CSS = """
<style>
/* ── Global typography & background ── */
html, body, [data-testid="stAppViewContainer"] {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    background-color: #F1F5F9;
}

/* ── Hide Streamlit default top decoration ── */
#MainMenu, footer, [data-testid="stDecoration"] { display: none !important; }

/* ── Page header ── */
h1 { color: #1E40AF; font-weight: 700; margin-bottom: 0.2rem; }
h2 { color: #1E3A5F; font-weight: 600; }
h3 { color: #1E3A5F; font-weight: 600; }

/* ── Sidebar styling ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1E3A5F 0%, #1E40AF 100%);
    border-right: none;
}
[data-testid="stSidebar"] * { color: #E0EAFF !important; }
[data-testid="stSidebar"] .stPageLink a {
    color: #CBD5E1 !important;
    font-weight: 500;
    padding: 6px 0;
    display: block;
    transition: color 0.2s;
}
[data-testid="stSidebar"] .stPageLink a:hover { color: #FFFFFF !important; }
[data-testid="stSidebar"] hr { border-color: #3B5998 !important; }
[data-testid="stSidebar"] .stButton > button {
    background: rgba(255,255,255,0.15) !important;
    color: #FFFFFF !important;
    border: 1px solid rgba(255,255,255,0.3) !important;
    border-radius: 8px !important;
    font-weight: 500 !important;
}
[data-testid="stSidebar"] .stButton > button:hover {
    background: rgba(255,255,255,0.25) !important;
}

/* ── Metric cards ── */
[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
    padding: 16px 20px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.06);
}
[data-testid="stMetricLabel"] { color: #64748B !important; font-size: 0.85rem !important; }
[data-testid="stMetricValue"] { color: #1E40AF !important; font-weight: 700 !important; }

/* ── Job cards (st.container with border=True) ── */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: #FFFFFF !important;
    border: 1px solid #E2E8F0 !important;
    border-radius: 12px !important;
    padding: 16px !important;
    box-shadow: 0 1px 4px rgba(0,0,0,0.05) !important;
    transition: box-shadow 0.2s, transform 0.2s;
}
[data-testid="stVerticalBlockBorderWrapper"]:hover {
    box-shadow: 0 4px 16px rgba(37,99,235,0.12) !important;
    transform: translateY(-1px);
}

/* ── Primary buttons ── */
.stButton > button[kind="primary"],
.stButton > button {
    background: #2563EB !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    padding: 8px 18px !important;
    transition: background 0.2s, transform 0.1s;
}
.stButton > button:hover {
    background: #1D4ED8 !important;
    transform: translateY(-1px);
}

/* ── Progress bar (match score) ── */
[data-testid="stProgressBar"] > div > div {
    background: linear-gradient(90deg, #2563EB, #06B6D4) !important;
    border-radius: 8px !important;
}

/* ── Inline code / skill tags ── */
code {
    background: #EFF6FF !important;
    color: #1D4ED8 !important;
    border: 1px solid #BFDBFE !important;
    border-radius: 6px !important;
    padding: 2px 8px !important;
    font-size: 0.82rem !important;
    font-weight: 500 !important;
}

/* ── Tabs ── */
[data-testid="stTabs"] [role="tab"] {
    font-weight: 600;
    color: #64748B;
}
[data-testid="stTabs"] [role="tab"][aria-selected="true"] {
    color: #2563EB;
    border-bottom: 2px solid #2563EB;
}

/* ── Info / success / error boxes ── */
[data-testid="stAlert"] { border-radius: 10px !important; }

/* ── Text inputs ── */
input, textarea {
    border-radius: 8px !important;
    border: 1px solid #CBD5E1 !important;
}

/* ── Dataframe ── */
[data-testid="stDataFrame"] { border-radius: 10px; overflow: hidden; }

/* ── Expander ── */
details { background: #FFFFFF; border-radius: 10px !important; border: 1px solid #E2E8F0 !important; }
details summary { font-weight: 600; color: #1E3A5F; }
</style>
"""


def inject_css():
    """Call once at the top of every page to apply the global theme."""
    st.markdown(_CSS, unsafe_allow_html=True)


def render_sidebar():
    """
    Draw the consistent sidebar navigation + logout button.
    Call this on every page right after inject_css().
    """
    with st.sidebar:
        # ── Brand ──────────────────────────────────────────
        st.markdown("## 💼 JobAI")
        st.markdown(
            f"<small>Logged in as <b>{st.session_state.get('user_name','')}</b>"
            f"<br><code style='background:rgba(255,255,255,.15);color:#fff;"
            f"border:none;font-size:0.75rem;padding:2px 6px;border-radius:4px'>"
            f"{st.session_state.get('role','seeker').upper()}</code></small>",
            unsafe_allow_html=True
        )
        st.divider()

        # ── Navigation links ────────────────────────────────
        st.page_link("pages/2_Home.py",    label="🏠  Home / Job Feed")
        st.page_link("pages/3_Profile.py", label="🤖  AI Resume Matcher")
        st.page_link("pages/4_Jobs.py",    label="🔍  Browse & Filter Jobs")

        if st.session_state.get("role") == "employer":
            st.page_link("pages/5_Admin.py", label="⚙️  Admin Dashboard")

        st.divider()

        # ── Logout ──────────────────────────────────────────
        if st.button("🚪  Logout", use_container_width=True):
            for k in ["logged_in", "user_id", "user_name",
                      "role", "resume_text", "selected_job_id"]:
                st.session_state[k] = None
            st.session_state["logged_in"] = False
            st.switch_page("app.py")

        # ── Footer ──────────────────────────────────────────
        st.markdown(
            "<br><small style='color:rgba(255,255,255,.4)'>AI Job Recommender<br>"
            "4th Sem Minor Project · 100% Offline</small>",
            unsafe_allow_html=True
        )
