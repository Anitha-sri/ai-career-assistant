"""
AI Career Assistant & Resume Analyzer
Main entry point – Home Dashboard + shared session state initialization.
"""

import os
import sys
import streamlit as st
from dotenv import load_dotenv

# ── path setup ─────────────────────────────────────────────────────
sys.path.insert(0, os.path.dirname(__file__))
load_dotenv()

# ── page config (must be first Streamlit call) ─────────────────────
st.set_page_config(
    page_title="AI Career Assistant",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── global CSS ─────────────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

  html, body, [class*="css"] {
    font-family: 'Space Grotesk', sans-serif;
  }

  /* Dark gradient background */
  .stApp {
    background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
    min-height: 100vh;
  }

  /* Sidebar */
  [data-testid="stSidebar"] {
    background: rgba(20, 18, 50, 0.95) !important;
    border-right: 1px solid rgba(108,99,255,0.3);
  }
  [data-testid="stSidebar"] * { color: #e0e0ff !important; }

  /* Main headings */
  h1 { color: #ffffff !important; font-weight: 700 !important; letter-spacing: -0.5px; }
  h2 { color: #c8c5ff !important; font-weight: 600 !important; }
  h3 { color: #a8a5ee !important; font-weight: 500 !important; }

  /* Cards */
  .card {
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(108,99,255,0.25);
    border-radius: 16px;
    padding: 1.5rem;
    margin-bottom: 1rem;
    backdrop-filter: blur(10px);
    transition: transform 0.2s, border-color 0.2s;
  }
  .card:hover { transform: translateY(-2px); border-color: rgba(108,99,255,0.6); }

  .card-title {
    font-size: 1rem;
    font-weight: 600;
    color: #9d98ff;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-bottom: 0.5rem;
  }
  .card-value {
    font-size: 2.5rem;
    font-weight: 700;
    color: #ffffff;
    font-family: 'JetBrains Mono', monospace;
  }
  .card-sub { font-size: 0.85rem; color: #888; margin-top: 0.25rem; }

  /* Feature badges */
  .badge {
    display: inline-block;
    background: rgba(108,99,255,0.2);
    border: 1px solid rgba(108,99,255,0.4);
    border-radius: 20px;
    padding: 0.25rem 0.75rem;
    font-size: 0.8rem;
    color: #c8c5ff;
    margin: 0.2rem;
  }

  /* Score pills */
  .pill-good { background: rgba(6,214,160,0.15); border: 1px solid #06D6A0;
               border-radius: 8px; padding: 0.2rem 0.6rem; color: #06D6A0; }
  .pill-warn { background: rgba(255,209,102,0.15); border: 1px solid #FFD166;
               border-radius: 8px; padding: 0.2rem 0.6rem; color: #FFD166; }
  .pill-bad  { background: rgba(239,71,111,0.15); border: 1px solid #EF476F;
               border-radius: 8px; padding: 0.2rem 0.6rem; color: #EF476F; }

  /* Buttons */
  .stButton > button {
    background: linear-gradient(135deg, #6C63FF 0%, #48CAE4 100%) !important;
    border: none !important;
    border-radius: 10px !important;
    color: white !important;
    font-weight: 600 !important;
    letter-spacing: 0.03em !important;
    padding: 0.5rem 1.5rem !important;
    transition: opacity 0.2s !important;
  }
  .stButton > button:hover { opacity: 0.85 !important; }

  /* Input fields */
  .stTextInput > div > div > input,
  .stTextArea > div > div > textarea {
    background: rgba(255,255,255,0.06) !important;
    border: 1px solid rgba(108,99,255,0.3) !important;
    border-radius: 10px !important;
    color: #e0e0ff !important;
  }

  /* Tabs */
  .stTabs [data-baseweb="tab-list"] {
    background: rgba(255,255,255,0.04);
    border-radius: 12px;
    gap: 4px;
    padding: 4px;
  }
  .stTabs [data-baseweb="tab"] {
    border-radius: 8px;
    color: #888 !important;
    font-weight: 500;
  }
  .stTabs [aria-selected="true"] {
    background: rgba(108,99,255,0.35) !important;
    color: white !important;
  }

  /* Metrics */
  [data-testid="metric-container"] {
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(108,99,255,0.2);
    border-radius: 12px;
    padding: 0.75rem 1rem;
  }
  [data-testid="metric-container"] label { color: #9d98ff !important; }
  [data-testid="metric-container"] [data-testid="stMetricValue"] { color: #fff !important; }

  /* Divider */
  hr { border-color: rgba(108,99,255,0.2) !important; }

  /* Expander */
  .streamlit-expanderHeader {
    background: rgba(255,255,255,0.04) !important;
    border-radius: 10px !important;
    color: #c8c5ff !important;
  }

  /* Success / Info / Warning / Error boxes */
  .stAlert { border-radius: 12px !important; }

  /* Scrollbar */
  ::-webkit-scrollbar { width: 6px; }
  ::-webkit-scrollbar-track { background: transparent; }
  ::-webkit-scrollbar-thumb { background: rgba(108,99,255,0.4); border-radius: 3px; }
</style>
""", unsafe_allow_html=True)


# ── session state init ─────────────────────────────────────────────
def _init_state():
    defaults = {
        "resume_text": "",
        "parsed_resume": None,
        "ats_result": None,
        "jd_result": None,
        "interview_history": [],
        "current_question": "",
        "interview_level": "Intermediate",
        "roadmap_result": None,
        "improvement_result": None,
        "iq_result": None,
        "gemini_key": os.getenv("GEMINI_API_KEY", ""),
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


_init_state()


# ── sidebar ────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🚀 AI Career Assistant")
    st.markdown("---")

    # API key input

    st.success("✅ Gemini AI Connected")

    st.markdown("---")
    st.markdown("**Navigation**")
    st.markdown("""
    - 🏠 Home Dashboard *(this page)*
    - 📄 Resume Parser
    - 📊 ATS Analyzer
    - 🎯 JD Matcher
    - ✨ Resume Improver
    - ❓ Interview Questions
    - 🤖 Mock Interview
    - 🗺️ Learning Roadmap
    - 📈 Visual Analytics
    """)
    st.markdown("---")

    if st.session_state.resume_text:
        st.success("✅ Resume loaded")
        word_count = len(st.session_state.resume_text.split())
        st.caption(f"~{word_count} words extracted")
    else:
        st.info("📎 Upload a resume to get started")

    st.markdown("---")
    st.caption("Built with Streamlit · Gemini · Plotly")


# ── home page ──────────────────────────────────────────────────────
def home():
    # Hero
    st.markdown("""
    <div style="text-align:center; padding: 2rem 0 1rem;">
      <h1 style="font-size:3rem; background: linear-gradient(135deg,#6C63FF,#48CAE4);
          -webkit-background-clip:text; -webkit-text-fill-color:transparent;
          margin-bottom:0.5rem;">
        🚀 AI Career Assistant
      </h1>
      <p style="color:#a8a5ee; font-size:1.15rem; max-width:600px; margin:0 auto 1.5rem;">
        Analyze your resume, match job descriptions, ace interviews, and build
        a personalized learning roadmap — all powered by Google Gemini AI.
      </p>
    </div>
    """, unsafe_allow_html=True)

    # Feature cards
    features = [
        ("📄", "Resume Parser", "Extract name, email, skills, education & projects from PDF/DOCX"),
        ("📊", "ATS Analyzer", "Get your ATS score out of 100 with detailed section analysis"),
        ("🎯", "JD Matcher", "Paste any job description and see your match score instantly"),
        ("✨", "Resume Improver", "AI rewrites your summary, projects & achievements"),
        ("❓", "Interview Questions", "Generate HR, technical & project questions by level"),
        ("🤖", "Mock Interview", "Practice with AI and get scored feedback on every answer"),
        ("🗺️", "Learning Roadmap", "30-day personalized roadmap for skill gaps"),
        ("📈", "Visual Analytics", "Interactive Plotly charts for all your career insights"),
    ]

    cols = st.columns(4)
    for i, (icon, title, desc) in enumerate(features):
        with cols[i % 4]:
            st.markdown(f"""
            <div class="card">
              <div style="font-size:2rem; margin-bottom:0.5rem;">{icon}</div>
              <div class="card-title">{title}</div>
              <div style="color:#aaa; font-size:0.85rem;">{desc}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")

    # Summary metrics
    st.markdown("### 📊 Your Career Dashboard")
    c1, c2, c3, c4 = st.columns(4)

    ats = st.session_state.ats_result or {}
    jd = st.session_state.jd_result or {}
    resume_loaded = bool(st.session_state.resume_text)
    interview_count = len(st.session_state.interview_history)

    ats_score = ats.get("ats_score", "—")
    jd_score = jd.get("match_score", "—")
    avg_interview = (
        round(sum(h.get("score", 0) for h in st.session_state.interview_history) /
              interview_count, 1)
        if interview_count else "—"
    )

    with c1:
        st.metric("📄 Resume", "Loaded ✅" if resume_loaded else "Not loaded", "")
    with c2:
        st.metric("📊 ATS Score", f"{ats_score}/100" if ats_score != "—" else "—", "")
    with c3:
        st.metric("🎯 JD Match", f"{jd_score}%" if jd_score != "—" else "—", "")
    with c4:
        st.metric("🤖 Mock Interview Avg", f"{avg_interview}/10" if avg_interview != "—" else "—", "")

    st.markdown("---")

    # Quick tips
    st.markdown("### 💡 Quick Tips")
    t1, t2, t3 = st.columns(3)
    with t1:
        st.markdown("""
        <div class="card">
          <div class="card-title">🎯 ATS Target</div>
          <div style="color:#e0e0ff;">
            Aim for <span class="pill-good">70+</span> ATS score. 
            Use keywords from the job description and ensure all sections are present.
          </div>
        </div>
        """, unsafe_allow_html=True)
    with t2:
        st.markdown("""
        <div class="card">
          <div class="card-title">📝 Resume Format</div>
          <div style="color:#e0e0ff;">
            Keep resume to <span class="pill-warn">1–2 pages</span>. 
            Use bullet points, quantify achievements, and avoid graphics.
          </div>
        </div>
        """, unsafe_allow_html=True)
    with t3:
        st.markdown("""
        <div class="card">
          <div class="card-title">🤖 Interview Prep</div>
          <div style="color:#e0e0ff;">
            Practice the <span class="pill-good">STAR method</span>. 
            Situation, Task, Action, Result for behavioral questions.
          </div>
        </div>
        """, unsafe_allow_html=True)

    # Getting started
    if not resume_loaded:
        st.markdown("---")
        st.info("👈 **Get started**: Upload your resume on the **Resume Parser** page, then explore all features!")


home()
