"""
Page 7 – Learning Roadmap Generator
30-day personalized learning plan based on skill gaps.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
from services.gemini_service import GeminiService
from utils.chart_utils import roadmap_timeline

st.set_page_config(page_title="Learning Roadmap · AI Career", page_icon="🗺️", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&display=swap');
html,body,[class*="css"]{font-family:'Space Grotesk',sans-serif;}
.stApp{background:linear-gradient(135deg,#0f0c29 0%,#302b63 50%,#24243e 100%);}
[data-testid="stSidebar"]{background:rgba(20,18,50,0.95)!important;border-right:1px solid rgba(108,99,255,0.3);}
h1,h2,h3{color:#fff!important;}
.card{background:rgba(255,255,255,0.06);border:1px solid rgba(108,99,255,0.25);border-radius:16px;padding:1.25rem;margin-bottom:.75rem;}
.stButton>button{background:linear-gradient(135deg,#6C63FF,#48CAE4)!important;border:none!important;border-radius:10px!important;color:#fff!important;font-weight:600!important;}
.stTextInput>div>div>input{background:rgba(255,255,255,0.06)!important;border:1px solid rgba(108,99,255,0.3)!important;border-radius:10px!important;color:#e0e0ff!important;}
.week-card{border-radius:16px;padding:1.25rem;margin-bottom:.75rem;border:1px solid;}
.topic-chip{display:inline-block;background:rgba(255,255,255,0.08);border-radius:20px;padding:.2rem .65rem;color:#c8c5ff;margin:.15rem;font-size:.82rem;}
.priority-badge{display:inline-block;background:rgba(239,71,111,.2);border:1px solid #EF476F;border-radius:20px;padding:.2rem .65rem;color:#EF476F;margin:.15rem;font-size:.82rem;}
.resource-item{background:rgba(255,255,255,0.04);border-radius:10px;padding:.6rem 1rem;margin-bottom:.4rem;display:flex;gap:.75rem;align-items:flex-start;}
</style>
""", unsafe_allow_html=True)

st.markdown("# 🗺️ Learning Roadmap Generator")
st.markdown("Get a personalized 30-day learning plan to close your skill gaps.")
st.markdown("---")

parsed = st.session_state.get("parsed_resume")
jd_result = st.session_state.get("jd_result")

current_skills = parsed.get("Skills", []) if parsed else []
missing_skills = jd_result.get("missing_skills", []) if jd_result else []

# Manual input if no JD result
if not missing_skills:
    st.info("💡 Tip: Run the **JD Matcher** first to auto-populate missing skills, or enter them below.")
    manual_missing = st.text_input(
        "Enter skills to learn (comma-separated)",
        placeholder="e.g. Docker, Kubernetes, FastAPI, React",
    )
    if manual_missing:
        missing_skills = [s.strip() for s in manual_missing.split(",") if s.strip()]
else:
    st.success(f"✅ Using {len(missing_skills)} missing skills from JD Matcher")
    with st.expander("View missing skills"):
        chips = "".join(f'<span class="topic-chip">{s}</span>' for s in missing_skills)
        st.markdown(chips, unsafe_allow_html=True)

target_role = st.text_input(
    "🎯 Target Job Role",
    placeholder="e.g. Full Stack Developer, ML Engineer",
)

if st.button("🗺️ Generate 30-Day Roadmap", use_container_width=False):
    if not missing_skills and not target_role:
        st.error("Please provide missing skills or a target role.")
        st.stop()

    gemini = GeminiService()
    if not gemini.is_configured():
        st.error("Please add your Gemini API key in the sidebar.")
        st.stop()

    with st.spinner("🤖 Building your personalized roadmap..."):
        result = gemini.generate_roadmap(missing_skills, current_skills, target_role)

    if "error" in result:
        st.error(f"Failed: {result['error']}")
        st.stop()

    st.session_state["roadmap_result"] = result

result = st.session_state.get("roadmap_result")
if result and "error" not in result:
    st.markdown("---")
    st.markdown(f"### 🎯 30-Day Roadmap to: **{result.get('target_role', 'Your Goal')}**")

    # Timeline chart
    weeks = result.get("weekly_milestones", [])
    if weeks:
        st.plotly_chart(roadmap_timeline(weeks), use_container_width=True)

    # Weekly cards
    week_colors = [
        ("#6C63FF", "rgba(108,99,255,0.15)"),
        ("#48CAE4", "rgba(72,202,228,0.15)"),
        ("#06D6A0", "rgba(6,214,160,0.15)"),
        ("#FFD166", "rgba(255,209,102,0.15)"),
    ]

    st.markdown("### 📅 Weekly Milestones")
    for i, week in enumerate(weeks):
        border_color, bg_color = week_colors[i % 4]
        week_num = week.get("week", i + 1)
        theme = week.get("theme", "")
        goals = week.get("goals", [])
        topics = week.get("topics", [])
        hours = week.get("hours_per_day", 2)

        st.markdown(f"""
        <div class="week-card" style="background:{bg_color};border-color:{border_color};">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:.75rem;">
            <div>
              <span style="color:{border_color};font-weight:700;font-size:1.1rem;">Week {week_num}</span>
              <span style="color:#fff;font-size:1rem;margin-left:.5rem;">{theme}</span>
            </div>
            <span style="color:#888;font-size:.85rem;">~{hours}h/day</span>
          </div>
          <div style="margin-bottom:.5rem;">
            {"".join(f'<div style="color:#e0e0ff;font-size:.9rem;margin-bottom:.3rem;">✅ {g}</div>' for g in goals)}
          </div>
          <div>{"".join(f'<span class="topic-chip">{t}</span>' for t in topics)}</div>
        </div>
        """, unsafe_allow_html=True)

    # Priority topics
    priority = result.get("priority_topics", [])
    if priority:
        st.markdown("---")
        st.markdown("### 🔥 Priority Topics")
        badges = "".join(f'<span class="priority-badge">🔥 {p}</span>' for p in priority)
        st.markdown(f'<div class="card">{badges}</div>', unsafe_allow_html=True)

    # Daily schedule
    schedule = result.get("daily_schedule", "")
    if schedule:
        st.markdown("---")
        st.markdown("### ⏰ Suggested Daily Schedule")
        st.markdown(f'<div class="card"><div style="color:#e0e0ff;line-height:1.6;">{schedule}</div></div>', unsafe_allow_html=True)

    # Resources
    resources = result.get("resources", [])
    if resources:
        st.markdown("---")
        st.markdown("### 📚 Recommended Resources")
        type_icons = {"book": "📖", "course": "🎓", "video": "🎬", "docs": "📄"}
        for r in resources:
            icon = type_icons.get(r.get("type", ""), "🔗")
            st.markdown(f"""
            <div class="resource-item">
              <div style="font-size:1.5rem;">{icon}</div>
              <div>
                <div style="color:#c8c5ff;font-weight:600;">{r.get('name','')}</div>
                <div style="color:#888;font-size:.85rem;">{r.get('topic','')} · {r.get('url_hint','')}</div>
              </div>
            </div>
            """, unsafe_allow_html=True)

    # Success metrics
    metrics = result.get("success_metrics", [])
    if metrics:
        st.markdown("---")
        st.markdown("### 🏆 Success Metrics (After 30 Days)")
        for m in metrics:
            st.markdown(f"""
            <div class="card" style="border-left:3px solid #06D6A0;">
              <div style="color:#e0e0ff;">🏆 {m}</div>
            </div>
            """, unsafe_allow_html=True)
