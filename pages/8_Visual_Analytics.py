"""
Page 8 – Visual Analytics
Plotly dashboards for all career insights.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
from utils.chart_utils import (
    ats_gauge, section_scores_bar, skills_distribution,
    jd_match_gauge, skills_overlap_bar, interview_score_history,
)

st.set_page_config(page_title="Analytics · AI Career", page_icon="📈", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&display=swap');
html,body,[class*="css"]{font-family:'Space Grotesk',sans-serif;}
.stApp{background:linear-gradient(135deg,#0f0c29 0%,#302b63 50%,#24243e 100%);}
[data-testid="stSidebar"]{background:rgba(20,18,50,0.95)!important;border-right:1px solid rgba(108,99,255,0.3);}
h1,h2,h3{color:#fff!important;}
.card{background:rgba(255,255,255,0.06);border:1px solid rgba(108,99,255,0.25);border-radius:16px;padding:1.25rem;margin-bottom:.75rem;}
.stat-card{background:rgba(255,255,255,0.06);border:1px solid rgba(108,99,255,0.25);border-radius:16px;padding:1.5rem;text-align:center;}
</style>
""", unsafe_allow_html=True)

st.markdown("# 📈 Visual Analytics")
st.markdown("All your career insights in one place.")
st.markdown("---")

# Pull session data
parsed = st.session_state.get("parsed_resume") or {}
ats_result = st.session_state.get("ats_result") or {}
jd_result = st.session_state.get("jd_result") or {}
interview_history = st.session_state.get("interview_history") or []
skills = parsed.get("Skills", []) if parsed else []

has_any = any([parsed, ats_result, jd_result, interview_history])

if not has_any:
    st.info("📊 No data yet. Upload your resume and run the analyses to see visualizations here.")
    st.markdown("""
    <div style="text-align:center;padding:3rem;background:rgba(255,255,255,0.03);border-radius:16px;border:2px dashed rgba(108,99,255,0.3);">
      <div style="font-size:3rem;">📈</div>
      <div style="color:#888;font-size:1.1rem;margin-top:.5rem;">Complete the following to populate your analytics:</div>
      <div style="color:#a8a5ee;margin-top:.75rem;line-height:2;">
        1. Upload resume → Resume Parser<br>
        2. Analyze ATS → ATS Analyzer<br>
        3. Match JD → JD Matcher<br>
        4. Do mock interview → Mock Interview
      </div>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

# ── Summary stats ─────────────────────────────────────────────────
st.markdown("### 📊 Summary Statistics")
s1, s2, s3, s4 = st.columns(4)

ats_score = ats_result.get("ats_score", None)
jd_score = jd_result.get("match_score", None)
skill_count = len(skills)
interview_avg = (
    round(sum(h.get("score", 0) for h in interview_history) / len(interview_history), 1)
    if interview_history else None
)

def stat_card(icon, label, value, color="#6C63FF"):
    return f"""
    <div class="stat-card">
      <div style="font-size:2rem;">{icon}</div>
      <div style="color:{color};font-size:2rem;font-weight:700;font-family:'JetBrains Mono',monospace;">{value}</div>
      <div style="color:#888;font-size:.85rem;margin-top:.25rem;">{label}</div>
    </div>
    """

with s1:
    st.markdown(stat_card("📊", "ATS Score", f"{ats_score}/100" if ats_score else "—",
                          "#06D6A0" if ats_score and ats_score >= 70 else "#FFD166" if ats_score else "#666"),
                unsafe_allow_html=True)
with s2:
    st.markdown(stat_card("🎯", "JD Match", f"{jd_score}%" if jd_score else "—",
                          "#06D6A0" if jd_score and jd_score >= 70 else "#FFD166" if jd_score else "#666"),
                unsafe_allow_html=True)
with s3:
    st.markdown(stat_card("🛠️", "Skills Found", str(skill_count) if skill_count else "—", "#48CAE4"),
                unsafe_allow_html=True)
with s4:
    st.markdown(stat_card("🤖", "Interview Avg", f"{interview_avg}/10" if interview_avg else "—",
                          "#06D6A0" if interview_avg and interview_avg >= 7 else "#FFD166" if interview_avg else "#666"),
                unsafe_allow_html=True)

st.markdown("---")

# ── ATS section ───────────────────────────────────────────────────
if ats_result and "error" not in ats_result:
    st.markdown("### 📊 ATS Analysis")
    ch1, ch2 = st.columns(2)
    with ch1:
        st.plotly_chart(ats_gauge(ats_result.get("ats_score", 0)), use_container_width=True)
    with ch2:
        section_scores = ats_result.get("section_scores", {})
        if section_scores:
            st.plotly_chart(section_scores_bar(section_scores), use_container_width=True)

# ── Skills distribution ────────────────────────────────────────────
if skills:
    st.markdown("---")
    st.markdown("### 🛠️ Skills Distribution")
    st.plotly_chart(skills_distribution(skills), use_container_width=True)

# ── JD Match section ──────────────────────────────────────────────
if jd_result and "error" not in jd_result:
    st.markdown("---")
    st.markdown("### 🎯 Job Description Match")
    ch1, ch2 = st.columns(2)
    with ch1:
        st.plotly_chart(jd_match_gauge(jd_result.get("match_score", 0)), use_container_width=True)
    with ch2:
        matching = jd_result.get("matching_skills", [])
        missing = jd_result.get("missing_skills", [])
        st.plotly_chart(skills_overlap_bar(matching, missing), use_container_width=True)

# ── Interview Performance ──────────────────────────────────────────
if interview_history:
    st.markdown("---")
    st.markdown("### 🤖 Mock Interview Performance")
    st.plotly_chart(interview_score_history(interview_history), use_container_width=True)

    # Breakdown table
    import pandas as pd
    rows = [
        {
            "Q#": i + 1,
            "Question": h["question"][:60] + "...",
            "Score": h.get("score", 0),
        }
        for i, h in enumerate(interview_history)
    ]
    df = pd.DataFrame(rows)
    st.dataframe(
        df,
        use_container_width=True,
        column_config={
            "Score": st.column_config.ProgressColumn("Score", min_value=0, max_value=10),
        },
        hide_index=True,
    )
