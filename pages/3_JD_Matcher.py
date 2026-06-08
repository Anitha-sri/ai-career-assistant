"""
Page 3 – Job Description Matcher
Paste a JD and see your match score.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
from services.gemini_service import GeminiService
from utils.chart_utils import jd_match_gauge, skills_overlap_bar

st.set_page_config(page_title="JD Matcher · AI Career", page_icon="🎯", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&display=swap');
html,body,[class*="css"]{font-family:'Space Grotesk',sans-serif;}
.stApp{background:linear-gradient(135deg,#0f0c29 0%,#302b63 50%,#24243e 100%);}
[data-testid="stSidebar"]{background:rgba(20,18,50,0.95)!important;border-right:1px solid rgba(108,99,255,0.3);}
h1,h2,h3{color:#fff!important;}
.card{background:rgba(255,255,255,0.06);border:1px solid rgba(108,99,255,0.25);border-radius:16px;padding:1.25rem;margin-bottom:0.75rem;}
.stButton>button{background:linear-gradient(135deg,#6C63FF,#48CAE4)!important;border:none!important;border-radius:10px!important;color:#fff!important;font-weight:600!important;}
.stTextArea>div>div>textarea{background:rgba(255,255,255,0.06)!important;border:1px solid rgba(108,99,255,0.3)!important;border-radius:10px!important;color:#e0e0ff!important;}
.chip-green{display:inline-block;background:rgba(6,214,160,.15);border:1px solid #06D6A0;border-radius:20px;padding:.2rem .6rem;color:#06D6A0;margin:.15rem;font-size:.82rem;}
.chip-red{display:inline-block;background:rgba(239,71,111,.15);border:1px solid #EF476F;border-radius:20px;padding:.2rem .6rem;color:#EF476F;margin:.15rem;font-size:.82rem;}
</style>
""", unsafe_allow_html=True)

st.markdown("# 🎯 Job Description Matcher")
st.markdown("Paste a job description to see how well your resume matches.")
st.markdown("---")

resume_text = st.session_state.get("resume_text", "")
if not resume_text:
    st.warning("⚠️ No resume loaded. Please upload on the **Resume Parser** page first.")
    st.stop()

jd_text = st.text_area(
    "📋 Paste Job Description",
    height=250,
    placeholder="Paste the full job description here...",
    help="Include the full JD for best results",
)

if st.button("🎯 Calculate Match Score", use_container_width=False):
    if not jd_text.strip():
        st.error("Please paste a job description.")
        st.stop()

    gemini = GeminiService()
    if not gemini.is_configured():
        st.error("Please add your Gemini API key in the sidebar.")
        st.stop()

    with st.spinner("🤖 Matching your resume to the JD..."):
        result = gemini.match_jd(resume_text, jd_text)

    if "error" in result:
        st.error(f"Matching failed: {result['error']}")
        st.stop()

    st.session_state["jd_result"] = result

result = st.session_state.get("jd_result")
if result and "error" not in result:
    score = result.get("match_score", 0)
    matching = result.get("matching_skills", [])
    missing = result.get("missing_skills", [])
    extra = result.get("extra_skills", [])
    recs = result.get("recommendations", [])
    kw = result.get("keyword_analysis", {})

    st.markdown("---")
    st.markdown("### 📊 Match Results")

    ch1, ch2 = st.columns(2)
    with ch1:
        st.plotly_chart(jd_match_gauge(score), use_container_width=True)

        # Status label
        if score >= 70:
            st.markdown('<div style="text-align:center;color:#06D6A0;font-size:1.1rem;font-weight:600;">🟢 Strong Match</div>', unsafe_allow_html=True)
        elif score >= 40:
            st.markdown('<div style="text-align:center;color:#FFD166;font-size:1.1rem;font-weight:600;">🟡 Moderate Match</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div style="text-align:center;color:#EF476F;font-size:1.1rem;font-weight:600;">🔴 Weak Match</div>', unsafe_allow_html=True)

    with ch2:
        st.plotly_chart(skills_overlap_bar(matching, missing), use_container_width=True)

        # Keyword stats
        if kw:
            st.markdown(f"""
            <div class="card">
              <div style="color:#9d98ff;font-size:.8rem;font-weight:600;text-transform:uppercase;letter-spacing:.05em;">Keyword Analysis</div>
              <div style="display:flex;justify-content:space-between;margin-top:.5rem;">
                <div style="text-align:center;">
                  <div style="color:#fff;font-size:1.5rem;font-weight:700;">{kw.get('total_jd_keywords',0)}</div>
                  <div style="color:#888;font-size:.8rem;">JD Keywords</div>
                </div>
                <div style="text-align:center;">
                  <div style="color:#06D6A0;font-size:1.5rem;font-weight:700;">{kw.get('matched_keywords',0)}</div>
                  <div style="color:#888;font-size:.8rem;">Matched</div>
                </div>
                <div style="text-align:center;">
                  <div style="color:#6C63FF;font-size:1.5rem;font-weight:700;">{kw.get('match_percentage',0):.0f}%</div>
                  <div style="color:#888;font-size:.8rem;">Coverage</div>
                </div>
              </div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("### ✅ Matching Skills")
        if matching:
            chips = "".join(f'<span class="chip-green">✓ {s}</span>' for s in matching)
            st.markdown(f'<div class="card">{chips}</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="card"><span style="color:#888;">None detected</span></div>', unsafe_allow_html=True)

    with c2:
        st.markdown("### ❌ Missing Skills")
        if missing:
            chips = "".join(f'<span class="chip-red">✗ {s}</span>' for s in missing)
            st.markdown(f'<div class="card">{chips}</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="card"><span style="color:#06D6A0;">No critical gaps!</span></div>', unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### 💡 Recommendations")
    for i, rec in enumerate(recs, 1):
        st.markdown(f"""
        <div class="card" style="display:flex;gap:1rem;align-items:flex-start;">
          <div style="background:rgba(72,202,228,.2);border-radius:50%;width:28px;height:28px;
               display:flex;align-items:center;justify-content:center;color:#48CAE4;font-weight:700;flex-shrink:0;">{i}</div>
          <div style="color:#e0e0ff;line-height:1.5;">{rec}</div>
        </div>
        """, unsafe_allow_html=True)
