# 🚀 AI Career Assistant & Resume Analyzer

A production-quality web application that analyzes resumes, matches job descriptions, generates interview questions, runs AI mock interviews, and creates personalized learning roadmaps — all powered by **Google Gemini AI**.

---
## 📸 Features

| Page | Feature |
|------|---------|
| 🏠 Home Dashboard | Overview, summary metrics, quick tips |
| 📄 Resume Parser | Extract name, email, phone, skills, education, projects from PDF/DOCX |
| 📊 ATS Analyzer | ATS score out of 100 with section breakdowns and suggestions |
| 🎯 JD Matcher | Match score, missing/matching skills, keyword analysis |
| ✨ Resume Improver | AI-rewritten summary, projects, achievements, action verbs |
| ❓ Interview Questions | HR, technical & project questions (Beginner/Intermediate/Advanced) |
| 🤖 Mock Interview | Turn-by-turn AI interview with scored feedback |
| 🗺️ Learning Roadmap | 30-day personalized learning plan with weekly milestones |
| 📈 Visual Analytics | Plotly dashboards: gauges, bars, pie charts, timeline |

---

## 🗂️ Project Structure

```
ai_career_assistant/
│
├── app.py                          # Main entry / Home Dashboard
├── requirements.txt
├── .env.example
├── README.md
│
├── pages/
│   ├── 1_📄_Resume_Parser.py
│   ├── 2_📊_ATS_Analyzer.py
│   ├── 3_🎯_JD_Matcher.py
│   ├── 4_✨_Resume_Improver.py
│   ├── 5_❓_Interview_Questions.py
│   ├── 6_🤖_Mock_Interview.py
│   ├── 7_🗺️_Learning_Roadmap.py
│   └── 8_📈_Visual_Analytics.py
│
├── services/
│   ├── __init__.py
│   └── gemini_service.py           # GeminiService class (all AI calls)
│
└── utils/
    ├── __init__.py
    ├── resume_parser.py             # PDF/DOCX parsing
    └── chart_utils.py              # Plotly chart builders
```

---

## ⚙️ Setup & Run Locally

### 1. Clone or download the project

```bash
git clone <your-repo-url>
cd ai_career_assistant
```

### 2. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment

```bash
cp .env.example .env
# Edit .env and add your Gemini API key
```

Get your **free** Gemini API key at: https://aistudio.google.com/app/apikey

### 5. Run the application

```bash
streamlit run app.py
```

Open your browser at `http://localhost:8501`

---

## 🌐 Deploy to Streamlit Cloud (Free)

1. **Push to GitHub**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin https://github.com/yourusername/ai-career-assistant.git
   git push -u origin main
   ```

2. **Go to** [share.streamlit.io](https://share.streamlit.io)

3. **New app** → Connect your GitHub repo → Set main file as `app.py`

4. **Add secrets**: In Streamlit Cloud dashboard → Settings → Secrets:
   ```toml
   GEMINI_API_KEY = "your_key_here"
   ```

5. **Deploy** → Your app is live!

---

## 🛠️ Tech Stack

| Technology | Purpose |
|-----------|---------|
| Python 3.10+ | Core language |
| Streamlit | Web UI framework |
| Google Gemini 1.5 Flash | AI analysis (free tier) |
| Plotly | Interactive charts |
| Pandas | Data manipulation |
| PyPDF | PDF text extraction |
| python-docx | DOCX text extraction |
| python-dotenv | Environment variable management |

---

## 🎨 Architecture

- **`GeminiService`** — Centralized AI service class with prompt templates for ATS analysis, JD matching, interview generation, answer evaluation, and roadmap generation.
- **`ResumeParser`** — Heuristic-based parser using regex + keyword matching. No external NLP libraries required.
- **`chart_utils`** — All Plotly chart factory functions with consistent dark theme.
- **Session State** — All data (resume text, parsed info, scores, interview history) stored in `st.session_state`. No database required.

---

## 📝 Usage Workflow

1. **Upload Resume** on the Resume Parser page
2. **Analyze ATS** to get your score and section breakdown
3. **Paste a Job Description** on the JD Matcher to see your match
4. **Get AI Improvements** on the Resume Improver page
5. **Generate Interview Questions** at your target level
6. **Practice Mock Interview** with AI evaluation
7. **Build Learning Roadmap** for skill gaps
8. **View All Analytics** on the Visual Analytics page

---

## ⚠️ Notes

- Gemini API free tier has rate limits (15 RPM). If you hit them, wait a minute and retry.
- Resume parsing is heuristic-based. For best results, use standard resume formats.
- All data is stored in session state and clears when you close the browser tab.

---
## 🌐 Live Application

**Access the application:**  
[AI Career Assistant & Resume Analyzer](https://ai-career-assistant-1211.streamlit.app/)
