"""
Page 6 – AI Mock Interview
Turn-by-turn interview with Gemini evaluating each answer.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
from services.gemini_service import GeminiService
from utils.chart_utils import interview_score_history

st.set_page_config(page_title="Mock Interview · AI Career", page_icon="🤖", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&display=swap');
html,body,[class*="css"]{font-family:'Space Grotesk',sans-serif;}
.stApp{background:linear-gradient(135deg,#0f0c29 0%,#302b63 50%,#24243e 100%);}
[data-testid="stSidebar"]{background:rgba(20,18,50,0.95)!important;border-right:1px solid rgba(108,99,255,0.3);}
h1,h2,h3{color:#fff!important;}
.card{background:rgba(255,255,255,0.06);border:1px solid rgba(108,99,255,0.25);border-radius:16px;padding:1.25rem;margin-bottom:.75rem;}
.stButton>button{background:linear-gradient(135deg,#6C63FF,#48CAE4)!important;border:none!important;border-radius:10px!important;color:#fff!important;font-weight:600!important;}
.stTextArea>div>div>textarea{background:rgba(255,255,255,0.06)!important;border:1px solid rgba(108,99,255,0.3)!important;border-radius:10px!important;color:#e0e0ff!important;}
.q-box{background:rgba(108,99,255,0.12);border:1px solid rgba(108,99,255,0.4);border-radius:12px;padding:1.25rem;margin:1rem 0;color:#e0e0ff;font-size:1.05rem;line-height:1.6;}
.score-big{font-size:3rem;font-weight:700;font-family:'JetBrains Mono',monospace;}
.hist-item{background:rgba(255,255,255,0.04);border-radius:10px;padding:.6rem 1rem;margin-bottom:.4rem;display:flex;justify-content:space-between;align-items:center;}
.stSelectbox>div>div{background:rgba(255,255,255,0.06)!important;border:1px solid rgba(108,99,255,0.3)!important;border-radius:10px!important;color:#e0e0ff!important;}
</style>
""", unsafe_allow_html=True)

st.markdown("# 🤖 AI Mock Interview")
st.markdown("Practice with an AI interviewer and get instant scored feedback.")
st.markdown("---")

resume_text = st.session_state.get("resume_text", "")
if not resume_text:
    st.warning("⚠️ No resume loaded. Please upload on the **Resume Parser** page first.")
    st.stop()

# Controls
c1, c2, c3 = st.columns([2, 2, 2])
with c1:
    level = st.selectbox("🎚️ Level", ["Beginner", "Intermediate", "Advanced"], index=1)
with c2:
    st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
    if st.button("▶️ Start / Next Question"):
        gemini = GeminiService()
        if not gemini.is_configured():
            st.error("Add your Gemini API key in the sidebar.")
            st.stop()

        asked = [h["question"] for h in st.session_state.get("interview_history", [])]
        with st.spinner("Generating next question..."):
            q = gemini.get_next_question(resume_text, asked, level)
        st.session_state["current_question"] = q
        st.session_state["interview_level"] = level
        st.session_state["last_evaluation"] = None
        st.rerun()

with c3:
    st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
    if st.button("🗑️ Reset Interview"):
        st.session_state["interview_history"] = []
        st.session_state["current_question"] = ""
        st.session_state["last_evaluation"] = None
        st.rerun()

st.markdown("---")

current_q = st.session_state.get("current_question", "")

if current_q:
    st.markdown("### 🤔 Current Question")
    st.markdown(f'<div class="q-box">🎙️ {current_q}</div>', unsafe_allow_html=True)

    user_answer = st.text_area(
        "📝 Your Answer",
        height=150,
        placeholder="Type your answer here...",
        key=f"answer_{len(st.session_state.get('interview_history',[]))}",
    )

    if st.button("📤 Submit Answer"):
        if not user_answer.strip():
            st.error("Please enter an answer before submitting.")
            st.stop()

        gemini = GeminiService()
        if not gemini.is_configured():
            st.error("Add your Gemini API key in the sidebar.")
            st.stop()

        with st.spinner("🤖 Evaluating your answer..."):
            evaluation = gemini.evaluate_answer(current_q, user_answer, resume_text)

        if "error" in evaluation:
            st.error(f"Evaluation failed: {evaluation['error']}")
            st.stop()

        # Save to history
        record = {
            "question": current_q,
            "answer": user_answer,
            **evaluation,
        }
        history = st.session_state.get("interview_history", [])
        history.append(record)
        st.session_state["interview_history"] = history
        st.session_state["last_evaluation"] = evaluation
        st.session_state["current_question"] = ""
        st.rerun()

else:
    if not st.session_state.get("interview_history"):
        st.markdown("""
        <div style="text-align:center;padding:3rem;background:rgba(255,255,255,0.03);border-radius:16px;border:2px dashed rgba(108,99,255,0.3);">
          <div style="font-size:3rem;">🎙️</div>
          <div style="color:#888;font-size:1.1rem;margin-top:.5rem;">Press <strong style="color:#c8c5ff;">▶️ Start / Next Question</strong> to begin your mock interview</div>
        </div>
        """, unsafe_allow_html=True)

# Show last evaluation
last_eval = st.session_state.get("last_evaluation")
if last_eval and "error" not in last_eval:
    st.markdown("---")
    st.markdown("### 📊 Last Answer Evaluation")

    score = last_eval.get("score", 0)
    score_color = "#06D6A0" if score >= 7 else "#FFD166" if score >= 4 else "#EF476F"

    ev1, ev2 = st.columns([1, 2])
    with ev1:
        st.markdown(f"""
        <div class="card" style="text-align:center;">
          <div style="color:#9d98ff;font-size:.8rem;font-weight:600;text-transform:uppercase;">Score</div>
          <div class="score-big" style="color:{score_color};">{score}<span style="font-size:1.5rem;color:#666;">/10</span></div>
          <div style="color:#888;font-size:.85rem;margin-top:.25rem;">{'Excellent!' if score>=8 else 'Good' if score>=6 else 'Needs Work'}</div>
        </div>
        """, unsafe_allow_html=True)

        strengths = last_eval.get("strengths", [])
        improvements = last_eval.get("improvements", [])

        if strengths:
            st.markdown("**✅ Strengths:**")
            for s in strengths:
                st.markdown(f'<div style="color:#06D6A0;font-size:.85rem;margin-bottom:.25rem;">✓ {s}</div>', unsafe_allow_html=True)

    with ev2:
        feedback = last_eval.get("feedback", "")
        if feedback:
            st.markdown(f"""
            <div class="card">
              <div style="color:#9d98ff;font-size:.8rem;font-weight:600;margin-bottom:.5rem;">FEEDBACK</div>
              <div style="color:#e0e0ff;line-height:1.6;">{feedback}</div>
            </div>
            """, unsafe_allow_html=True)

        suggested = last_eval.get("suggested_answer", "")
        if suggested:
            with st.expander("💡 Model Answer"):
                st.markdown(f'<div style="color:#c8c5ff;line-height:1.6;">{suggested}</div>', unsafe_allow_html=True)

        if improvements:
            st.markdown("**🔧 Areas to Improve:**")
            for imp in improvements:
                st.markdown(f'<div style="color:#FFD166;font-size:.85rem;margin-bottom:.25rem;">→ {imp}</div>', unsafe_allow_html=True)

    kw_used = last_eval.get("keywords_used", [])
    kw_missed = last_eval.get("keywords_missed", [])
    if kw_used or kw_missed:
        st.markdown(f"""
        <div class="card">
          <div style="color:#9d98ff;font-size:.8rem;font-weight:600;margin-bottom:.5rem;">KEYWORD USAGE</div>
          <div>
            <span style="color:#888;font-size:.85rem;">Used: </span>
            {"".join(f'<span style="background:rgba(6,214,160,.15);border:1px solid #06D6A0;border-radius:20px;padding:.1rem .5rem;color:#06D6A0;margin:.1rem;font-size:.8rem;">{k}</span>' for k in kw_used)}
          </div>
          <div style="margin-top:.4rem;">
            <span style="color:#888;font-size:.85rem;">Missed: </span>
            {"".join(f'<span style="background:rgba(239,71,111,.15);border:1px solid #EF476F;border-radius:20px;padding:.1rem .5rem;color:#EF476F;margin:.1rem;font-size:.8rem;">{k}</span>' for k in kw_missed)}
          </div>
        </div>
        """, unsafe_allow_html=True)

# Interview History
history = st.session_state.get("interview_history", [])
if history:
    st.markdown("---")
    st.markdown(f"### 📋 Interview History ({len(history)} questions)")

    avg = sum(h.get("score", 0) for h in history) / len(history)
    st.markdown(f'<div style="color:#9d98ff;margin-bottom:1rem;">Average Score: <strong style="color:#fff;">{avg:.1f}/10</strong></div>', unsafe_allow_html=True)

    st.plotly_chart(interview_score_history(history), use_container_width=True)

    for i, h in enumerate(reversed(history), 1):
        score = h.get("score", 0)
        score_color = "#06D6A0" if score >= 7 else "#FFD166" if score >= 4 else "#EF476F"
        with st.expander(f"Q{len(history)-i+1}: {h['question'][:80]}... — Score: {score}/10"):
            st.markdown(f"**Your Answer:** {h.get('answer','')}")
            st.markdown(f"**Feedback:** {h.get('feedback','')}")
