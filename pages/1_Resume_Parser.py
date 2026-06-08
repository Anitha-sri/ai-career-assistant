"""
Page 1 – Resume Parser
Upload PDF/DOCX and extract structured information.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
from utils.resume_parser import ResumeParser

st.set_page_config(page_title="Resume Parser · AI Career", page_icon="📄", layout="wide")

# Shared CSS
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&display=swap');
html, body, [class*="css"] { font-family: 'Space Grotesk', sans-serif; }
.stApp { background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%); }
[data-testid="stSidebar"] { background: rgba(20,18,50,0.95) !important; border-right: 1px solid rgba(108,99,255,0.3); }
h1,h2,h3 { color: #fff !important; }
.card { background: rgba(255,255,255,0.06); border: 1px solid rgba(108,99,255,0.25); border-radius:16px; padding:1.25rem; margin-bottom:0.75rem; }
.label { color:#9d98ff; font-size:0.8rem; font-weight:600; text-transform:uppercase; letter-spacing:0.05em; margin-bottom:0.25rem; }
.value { color:#fff; font-size:1rem; }
.skill-chip { display:inline-block; background:rgba(108,99,255,0.2); border:1px solid rgba(108,99,255,0.4); border-radius:20px; padding:0.2rem 0.65rem; font-size:0.8rem; color:#c8c5ff; margin:0.15rem; }
.stButton>button { background:linear-gradient(135deg,#6C63FF,#48CAE4)!important; border:none!important; border-radius:10px!important; color:#fff!important; font-weight:600!important; }
</style>
""", unsafe_allow_html=True)

st.markdown("# 📄 Resume Parser")
st.markdown("Upload your resume and extract key information automatically.")
st.markdown("---")

uploaded = st.file_uploader(
    "Upload Resume (PDF or DOCX)",
    type=["pdf", "docx", "doc"],
    help="Max 10 MB",
)

if uploaded:
    file_bytes = uploaded.read()
    ext = uploaded.name.rsplit(".", 1)[-1].lower()

    with st.spinner("🔍 Parsing your resume..."):
        parsed = ResumeParser.parse(file_bytes, ext)

    # Save to session
    st.session_state["resume_text"] = parsed.raw_text
    st.session_state["parsed_resume"] = parsed.to_dict()

    st.success(f"✅ Successfully parsed **{uploaded.name}**")
    st.markdown("---")

    # ── Contact Info ──────────────────────────────────────────────
    st.markdown("### 👤 Contact Information")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(f"""
        <div class="card">
          <div class="label">Full Name</div>
          <div class="value" style="font-size:1.3rem;font-weight:600;">{parsed.name or "—"}</div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown(f"""
        <div class="card">
          <div class="label">Email</div>
          <div class="value">{parsed.email or "—"}</div>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div class="card">
          <div class="label">Phone</div>
          <div class="value">{parsed.phone or "—"}</div>
        </div>
        """, unsafe_allow_html=True)
        links = []
        if parsed.linkedin:
            links.append(f'<a href="https://{parsed.linkedin}" target="_blank" style="color:#6C63FF;">{parsed.linkedin}</a>')
        if parsed.github:
            links.append(f'<a href="https://{parsed.github}" target="_blank" style="color:#48CAE4;">{parsed.github}</a>')
        st.markdown(f"""
        <div class="card">
          <div class="label">Links</div>
          <div class="value">{"  ·  ".join(links) if links else "—"}</div>
        </div>
        """, unsafe_allow_html=True)

    # ── Summary ──────────────────────────────────────────────────
    if parsed.summary:
        st.markdown("### 📝 Summary")
        st.markdown(f"""
        <div class="card">
          <div style="color:#ddd; line-height:1.6;">{parsed.summary}</div>
        </div>
        """, unsafe_allow_html=True)

    # ── Skills ────────────────────────────────────────────────────
    st.markdown("### 🛠️ Skills Detected")
    if parsed.skills:
        chips = "".join(f'<span class="skill-chip">{s}</span>' for s in parsed.skills)
        st.markdown(f'<div class="card">{chips}</div>', unsafe_allow_html=True)
        st.caption(f"Detected {len(parsed.skills)} skills")
    else:
        st.warning("No skills detected. Ensure your resume lists technologies and tools.")

    # ── Education ─────────────────────────────────────────────────
    st.markdown("### 🎓 Education")
    if parsed.education:
        for item in parsed.education:
            st.markdown(f"""
            <div class="card">
              <div style="color:#e0e0ff;">📚 {item}</div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("No education section detected.")

    # ── Experience ────────────────────────────────────────────────
    st.markdown("### 💼 Experience")
    if parsed.experience:
        for item in parsed.experience:
            st.markdown(f"""
            <div class="card">
              <div style="color:#e0e0ff;">🏢 {item}</div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("No experience section detected.")

    # ── Projects ─────────────────────────────────────────────────
    st.markdown("### 🔬 Projects")
    if parsed.projects:
        for item in parsed.projects:
            st.markdown(f"""
            <div class="card">
              <div style="color:#e0e0ff;">⚙️ {item}</div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("No projects section detected.")

    # ── Raw text toggle ───────────────────────────────────────────
    with st.expander("🔤 View Raw Extracted Text"):
        st.code(parsed.raw_text[:3000] + ("..." if len(parsed.raw_text) > 3000 else ""),
                language=None)

else:
    st.markdown("""
    <div style="text-align:center; padding:3rem; background:rgba(255,255,255,0.04);
         border:2px dashed rgba(108,99,255,0.3); border-radius:16px; color:#888;">
      <div style="font-size:3rem;">📎</div>
      <div style="font-size:1.1rem; margin-top:0.5rem;">Drop your PDF or DOCX resume here</div>
      <div style="font-size:0.85rem; margin-top:0.25rem; color:#666;">Supports PDF and DOCX formats</div>
    </div>
    """, unsafe_allow_html=True)

    if st.session_state.get("parsed_resume"):
        st.info("✅ Resume already loaded from a previous upload. Navigate to other pages to use it.")
