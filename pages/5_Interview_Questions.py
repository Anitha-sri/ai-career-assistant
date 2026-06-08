"""
Page 5 – Interview Question Generator
Generate HR, technical & project questions by level.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
from services.gemini_service import GeminiService

st.set_page_config(page_title="Interview Questions · AI Career", page_icon="❓", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&display=swap');
html,body,[class*="css"]{font-family:'Space Grotesk',sans-serif;}
.stApp{background:linear-gradient(135deg,#0f0c29 0%,#302b63 50%,#24243e 100%);}
[data-testid="stSidebar"]{background:rgba(20,18,50,0.95)!important;border-right:1px solid rgba(108,99,255,0.3);}
h1,h2,h3{color:#fff!important;}
.card{background:rgba(255,255,255,0.06);border:1px solid rgba(108,99,255,0.25);border-radius:16px;padding:1.25rem;margin-bottom:.75rem;}
.stButton>button{background:linear-gradient(135deg,#6C63FF,#48CAE4)!important;border:none!important;border-radius:10px!important;color:#fff!important;font-weight:600!important;}
.q-item{background:rgba(255,255,255,0.04);border-radius:10px;padding:.75rem 1rem;margin-bottom:.5rem;color:#e0e0ff;border-left:3px solid;}
.stSelectbox>div>div{background:rgba(255,255,255,0.06)!important;border:1px solid rgba(108,99,255,0.3)!important;border-radius:10px!important;color:#e0e0ff!important;}
.stTextInput>div>div>input{background:rgba(255,255,255,0.06)!important;border:1px solid rgba(108,99,255,0.3)!important;border-radius:10px!important;color:#e0e0ff!important;}
</style>
""", unsafe_allow_html=True)

st.markdown("# ❓ Interview Question Generator")
st.markdown("Generate tailored interview questions based on your resume and target level.")
st.markdown("---")

resume_text = st.session_state.get("resume_text", "")
if not resume_text:
    st.warning("⚠️ No resume loaded. Please upload on the **Resume Parser** page first.")
    st.stop()

col1, col2 = st.columns(2)
with col1:
    level = st.selectbox(
        "🎚️ Interview Level",
        ["Beginner", "Intermediate", "Advanced"],
        index=1,
    )
with col2:
    job_role = st.text_input(
        "💼 Target Job Role (optional)",
        placeholder="e.g. Python Developer, Data Scientist",
    )

if st.button("🎲 Generate Questions", use_container_width=False):
    gemini = GeminiService()
    if not gemini.is_configured():
        st.error("Please add your Gemini API key in the sidebar.")
        st.stop()

    with st.spinner("🤖 Generating interview questions..."):
        result = gemini.generate_interview_questions(resume_text, level, job_role)

    if "error" in result:
        st.error(f"Failed: {result['error']}")
        st.stop()

    st.session_state["iq_result"] = result
    st.session_state["interview_level"] = level

result = st.session_state.get("iq_result")
if result and "error" not in result:
    st.markdown("---")

    level_colors = {"Beginner": "#06D6A0", "Intermediate": "#FFD166", "Advanced": "#EF476F"}
    level_val = result.get("level", level)
    color = level_colors.get(level_val, "#6C63FF")

    st.markdown(f'<div style="margin-bottom:1.5rem;"><span style="background:rgba(0,0,0,0.3);border:1px solid {color};border-radius:8px;padding:.3rem .8rem;color:{color};font-weight:600;">Level: {level_val}</span></div>', unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["🧑‍💼 HR Questions", "⚙️ Technical Questions", "🔬 Project Questions"])

    with tab1:
        st.markdown("### HR & Behavioral Questions")
        for i, q in enumerate(result.get("hr_questions", []), 1):
            st.markdown(f'<div class="q-item" style="border-left-color:#48CAE4;"><strong style="color:#48CAE4;">Q{i}.</strong> {q}</div>', unsafe_allow_html=True)

    with tab2:
        st.markdown("### Technical Questions")
        for i, q in enumerate(result.get("technical_questions", []), 1):
            st.markdown(f'<div class="q-item" style="border-left-color:#6C63FF;"><strong style="color:#6C63FF;">Q{i}.</strong> {q}</div>', unsafe_allow_html=True)

    with tab3:
        st.markdown("### Project-Based Questions")
        for i, q in enumerate(result.get("project_questions", []), 1):
            st.markdown(f'<div class="q-item" style="border-left-color:#FFD166;"><strong style="color:#FFD166;">Q{i}.</strong> {q}</div>', unsafe_allow_html=True)

    tips = result.get("tips", [])
    if tips:
        st.markdown("---")
        st.markdown("### 💡 Interview Tips")
        for tip in tips:
            st.markdown(f"""
            <div class="card" style="border-left:3px solid #6C63FF;">
              <div style="color:#e0e0ff;">💡 {tip}</div>
            </div>
            """, unsafe_allow_html=True)

    # Export
    st.markdown("---")
    all_qs = []
    all_qs.append("=== HR QUESTIONS ===")
    all_qs += [f"{i+1}. {q}" for i, q in enumerate(result.get("hr_questions", []))]
    all_qs.append("\n=== TECHNICAL QUESTIONS ===")
    all_qs += [f"{i+1}. {q}" for i, q in enumerate(result.get("technical_questions", []))]
    all_qs.append("\n=== PROJECT QUESTIONS ===")
    all_qs += [f"{i+1}. {q}" for i, q in enumerate(result.get("project_questions", []))]

    st.download_button(
        "⬇️ Download Questions",
        data="\n".join(all_qs),
        file_name="interview_questions.txt",
        mime="text/plain",
    )
