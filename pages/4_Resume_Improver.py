"""
Page 4 – Resume Improvement Assistant
AI-powered resume rewriting using Gemini.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
from services.gemini_service import GeminiService

st.set_page_config(page_title="Resume Improver · AI Career", page_icon="✨", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap');
html,body,[class*="css"]{font-family:'Space Grotesk',sans-serif;}
.stApp{background:linear-gradient(135deg,#0f0c29 0%,#302b63 50%,#24243e 100%);}
[data-testid="stSidebar"]{background:rgba(20,18,50,0.95)!important;border-right:1px solid rgba(108,99,255,0.3);}
h1,h2,h3{color:#fff!important;}
.card{background:rgba(255,255,255,0.06);border:1px solid rgba(108,99,255,0.25);border-radius:16px;padding:1.25rem;margin-bottom:.75rem;}
.stButton>button{background:linear-gradient(135deg,#6C63FF,#48CAE4)!important;border:none!important;border-radius:10px!important;color:#fff!important;font-weight:600!important;}
.before{border-left:3px solid #EF476F;padding-left:.75rem;color:#ccc;font-style:italic;}
.after{border-left:3px solid #06D6A0;padding-left:.75rem;color:#e0e0ff;}
.verb-chip{display:inline-block;background:rgba(72,202,228,.15);border:1px solid #48CAE4;border-radius:20px;padding:.2rem .65rem;color:#48CAE4;margin:.15rem;font-size:.82rem;font-family:'JetBrains Mono',monospace;}
</style>
""", unsafe_allow_html=True)

st.markdown("# ✨ Resume Improvement Assistant")
st.markdown("Let AI rewrite your resume sections for maximum impact.")
st.markdown("---")

resume_text = st.session_state.get("resume_text", "")
if not resume_text:
    st.warning("⚠️ No resume loaded. Please upload on the **Resume Parser** page first.")
    st.stop()

if st.button("🪄 Generate Improvements", use_container_width=False):
    gemini = GeminiService()
    if not gemini.is_configured():
        st.error("Please add your Gemini API key in the sidebar.")
        st.stop()

    with st.spinner("✨ AI is improving your resume..."):
        result = gemini.improve_resume(resume_text)

    if "error" in result:
        st.error(f"Failed: {result['error']}")
        st.stop()

    st.session_state["improvement_result"] = result

result = st.session_state.get("improvement_result")
if result and "error" not in result:
    st.markdown("---")

    # Improved Summary
    st.markdown("### 📝 Improved Professional Summary")
    st.markdown(f"""
    <div class="card">
      <div style="color:#9d98ff;font-size:.8rem;font-weight:600;text-transform:uppercase;margin-bottom:.5rem;">AI-Generated Summary</div>
      <div style="color:#e0e0ff;line-height:1.7;font-size:1rem;">{result.get('improved_summary','')}</div>
      <div style="margin-top:.75rem;font-size:.8rem;color:#666;">Copy this to your resume's summary/objective section</div>
    </div>
    """, unsafe_allow_html=True)

    # Action Verbs
    verbs = result.get("action_verbs", [])
    if verbs:
        st.markdown("### ⚡ Power Action Verbs")
        chips = "".join(f'<span class="verb-chip">{v}</span>' for v in verbs)
        st.markdown(f'<div class="card">{chips}</div>', unsafe_allow_html=True)

    # Improved Projects
    projects = result.get("improved_projects", [])
    if projects:
        st.markdown("### 🔬 Improved Project Descriptions")
        for proj in projects:
            orig = proj.get("original", "")
            improved = proj.get("improved", "")
            if orig or improved:
                st.markdown(f"""
                <div class="card">
                  <div style="margin-bottom:.75rem;">
                    <div style="color:#EF476F;font-size:.75rem;font-weight:600;margin-bottom:.4rem;">BEFORE</div>
                    <div class="before">{orig or "—"}</div>
                  </div>
                  <div>
                    <div style="color:#06D6A0;font-size:.75rem;font-weight:600;margin-bottom:.4rem;">AFTER</div>
                    <div class="after">{improved or "—"}</div>
                  </div>
                </div>
                """, unsafe_allow_html=True)

    # Improved Achievements
    achievements = result.get("improved_achievements", [])
    if achievements:
        st.markdown("### 🏆 Quantified Achievements")
        for ach in achievements:
            orig = ach.get("original", "")
            improved = ach.get("improved", "")
            if orig or improved:
                st.markdown(f"""
                <div class="card">
                  <div style="margin-bottom:.75rem;">
                    <div style="color:#EF476F;font-size:.75rem;font-weight:600;margin-bottom:.4rem;">BEFORE</div>
                    <div class="before">{orig or "—"}</div>
                  </div>
                  <div>
                    <div style="color:#06D6A0;font-size:.75rem;font-weight:600;margin-bottom:.4rem;">AFTER</div>
                    <div class="after">{improved or "—"}</div>
                  </div>
                </div>
                """, unsafe_allow_html=True)

    # Overall Tips
    tips = result.get("overall_tips", [])
    if tips:
        st.markdown("### 💡 High-Impact Tips")
        for tip in tips:
            st.markdown(f"""
            <div class="card" style="border-left:3px solid #6C63FF;">
              <div style="color:#e0e0ff;">💡 {tip}</div>
            </div>
            """, unsafe_allow_html=True)
