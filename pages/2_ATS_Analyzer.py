"""
Page 2 – ATS Resume Analyzer
Analyze resume and generate ATS score with charts.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
from services.gemini_service import GeminiService
from utils.chart_utils import ats_gauge, section_scores_bar

st.set_page_config(page_title="ATS Analyzer · AI Career", page_icon="📊", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&display=swap');
html,body,[class*="css"]{font-family:'Space Grotesk',sans-serif;}
.stApp{background:linear-gradient(135deg,#0f0c29 0%,#302b63 50%,#24243e 100%);}
[data-testid="stSidebar"]{background:rgba(20,18,50,0.95)!important;border-right:1px solid rgba(108,99,255,0.3);}
h1,h2,h3{color:#fff!important;}
.card{background:rgba(255,255,255,0.06);border:1px solid rgba(108,99,255,0.25);border-radius:16px;padding:1.25rem;margin-bottom:0.75rem;}
.stButton>button{background:linear-gradient(135deg,#6C63FF,#48CAE4)!important;border:none!important;border-radius:10px!important;color:#fff!important;font-weight:600!important;}
.tag-good{display:inline-block;background:rgba(6,214,160,.15);border:1px solid #06D6A0;border-radius:8px;padding:.15rem .5rem;color:#06D6A0;margin:.15rem;font-size:.85rem;}
.tag-bad{display:inline-block;background:rgba(239,71,111,.15);border:1px solid #EF476F;border-radius:8px;padding:.15rem .5rem;color:#EF476F;margin:.15rem;font-size:.85rem;}
.tag-warn{display:inline-block;background:rgba(255,209,102,.15);border:1px solid #FFD166;border-radius:8px;padding:.15rem .5rem;color:#FFD166;margin:.15rem;font-size:.85rem;}
</style>
""", unsafe_allow_html=True)

st.markdown("# 📊 ATS Resume Analyzer")
st.markdown("Get your Applicant Tracking System score and detailed feedback.")
st.markdown("---")

resume_text = st.session_state.get("resume_text", "")

if not resume_text:
    st.warning("⚠️ No resume loaded. Please upload your resume on the **Resume Parser** page first.")
    st.stop()

st.success(f"✅ Resume loaded ({len(resume_text.split())} words)")

if st.button("🔍 Analyze ATS Score", use_container_width=False):
    gemini = GeminiService()
    if not gemini.is_configured():
        st.error("Please add your Gemini API key in the sidebar.")
        st.stop()

    with st.spinner("🤖 Analyzing your resume with AI..."):
        result = gemini.analyze_ats(resume_text)

    if "error" in result:
        st.error(f"Analysis failed: {result['error']}")
        st.stop()

    st.session_state["ats_result"] = result

# Show results if available
result = st.session_state.get("ats_result")
if result and "error" not in result:
    score = result.get("ats_score", 0)
    section_scores = result.get("section_scores", {})
    missing = result.get("missing_sections", [])
    strengths = result.get("strengths", [])
    weaknesses = result.get("weaknesses", [])
    suggestions = result.get("suggestions", [])

    st.markdown("---")

    # Score level
    if score >= 70:
        level_html = '<span style="color:#06D6A0;font-size:1.1rem;font-weight:600;">🟢 Good — ATS Friendly</span>'
    elif score >= 40:
        level_html = '<span style="color:#FFD166;font-size:1.1rem;font-weight:600;">🟡 Average — Needs Improvement</span>'
    else:
        level_html = '<span style="color:#EF476F;font-size:1.1rem;font-weight:600;">🔴 Poor — Major Issues</span>'

    # Charts row
    st.markdown("### 📈 Score Overview")
    ch1, ch2 = st.columns(2)
    with ch1:
        st.plotly_chart(ats_gauge(score), use_container_width=True)
        st.markdown(f"<div style='text-align:center;margin-top:-0.5rem;'>{level_html}</div>",
                    unsafe_allow_html=True)
    with ch2:
        if section_scores:
            st.plotly_chart(section_scores_bar(section_scores), use_container_width=True)

    st.markdown("---")

    # Details
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### ✅ Strengths")
        st.markdown('<div class="card">' +
                    "".join(f'<div class="tag-good">✓ {s}</div>' for s in strengths) +
                    "</div>", unsafe_allow_html=True)

        if missing:
            st.markdown("### ❌ Missing Sections")
            st.markdown('<div class="card">' +
                        "".join(f'<div class="tag-bad">✗ {m}</div>' for m in missing) +
                        "</div>", unsafe_allow_html=True)

    with col2:
        st.markdown("### ⚠️ Weaknesses")
        st.markdown('<div class="card">' +
                    "".join(f'<div class="tag-warn">⚠ {w}</div>' for w in weaknesses) +
                    "</div>", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### 💡 Improvement Suggestions")
    for i, suggestion in enumerate(suggestions, 1):
        st.markdown(f"""
        <div class="card" style="display:flex;gap:1rem;align-items:flex-start;">
          <div style="background:rgba(108,99,255,0.3);border-radius:50%;width:28px;height:28px;
               display:flex;align-items:center;justify-content:center;color:#fff;font-weight:700;
               flex-shrink:0;">{i}</div>
          <div style="color:#e0e0ff;line-height:1.5;">{suggestion}</div>
        </div>
        """, unsafe_allow_html=True)
