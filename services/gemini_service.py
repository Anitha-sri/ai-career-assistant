"""
GeminiService: Reusable wrapper around Google Generative AI (Gemini).
Handles initialization, prompt templating, and error handling.
"""

import os
import json
import re
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()


class GeminiService:
    """Centralized service for all Gemini API interactions."""

    MODEL_NAME = "gemini-2.5-flash"

    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY", "")
        if api_key:
            genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(self.MODEL_NAME)
        self._configured = bool(api_key)

    def is_configured(self) -> bool:
        return self._configured

    def _call(self, prompt: str) -> str:
        """Make a raw Gemini call and return text response."""
        if not self._configured:
            return "⚠️ Gemini API key not configured. Please add your GEMINI_API_KEY to the sidebar."
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"⚠️ Gemini API error: {str(e)}"

    def _call_json(self, prompt: str) -> dict:
        """Call Gemini and parse JSON response."""
        raw = self._call(prompt)
        try:
            cleaned = re.sub(r"```(?:json)?|```", "", raw).strip()
            return json.loads(cleaned)
        except Exception:
            return {"error": raw}

    # ─────────────────────────────────────────────
    # ATS ANALYSIS
    # ─────────────────────────────────────────────
    def analyze_ats(self, resume_text: str) -> dict:
        prompt = f"""
You are an expert ATS (Applicant Tracking System) analyst.
Analyze the following resume and return a JSON object with EXACTLY these keys:
{{
  "ats_score": <integer 0-100>,
  "missing_sections": [<list of missing important sections>],
  "strengths": [<list of 3-5 resume strengths>],
  "weaknesses": [<list of 3-5 resume weaknesses>],
  "suggestions": [<list of 5-7 actionable improvement suggestions>],
  "section_scores": {{
    "Contact Info": <0-100>,
    "Summary": <0-100>,
    "Skills": <0-100>,
    "Experience": <0-100>,
    "Education": <0-100>,
    "Projects": <0-100>,
    "Formatting": <0-100>
  }}
}}

Resume:
\"\"\"
{resume_text[:4000]}
\"\"\"

Respond with ONLY valid JSON, no markdown fences.
"""
        return self._call_json(prompt)

    # ─────────────────────────────────────────────
    # JD MATCHING
    # ─────────────────────────────────────────────
    def match_jd(self, resume_text: str, jd_text: str) -> dict:
        prompt = f"""
You are an expert recruiter and career advisor.
Compare the resume against the job description and return a JSON object with EXACTLY these keys:
{{
  "match_score": <integer 0-100>,
  "matching_skills": [<skills present in both resume and JD>],
  "missing_skills": [<skills in JD but missing from resume>],
  "extra_skills": [<skills in resume not required by JD>],
  "recommendations": [<list of 5 specific recommendations to improve match>],
  "keyword_analysis": {{
    "total_jd_keywords": <int>,
    "matched_keywords": <int>,
    "match_percentage": <float>
  }}
}}

Resume:
\"\"\"
{resume_text[:2500]}
\"\"\"

Job Description:
\"\"\"
{jd_text[:2500]}
\"\"\"

Respond with ONLY valid JSON, no markdown fences.
"""
        return self._call_json(prompt)

    # ─────────────────────────────────────────────
    # RESUME IMPROVEMENT
    # ─────────────────────────────────────────────
    def improve_resume(self, resume_text: str) -> dict:
        prompt = f"""
You are a professional resume writer and career coach.
Analyze the resume and return a JSON object with EXACTLY these keys:
{{
  "improved_summary": "<a powerful 3-4 sentence professional summary>",
  "improved_projects": [
    {{"original": "<original project text>", "improved": "<improved version with metrics and impact>"}}
  ],
  "action_verbs": [<list of 15 strong action verbs suitable for this candidate's field>],
  "improved_achievements": [
    {{"original": "<original achievement>", "improved": "<quantified, impactful version>"}}
  ],
  "overall_tips": [<3-5 high-impact improvement tips>]
}}

Resume:
\"\"\"
{resume_text[:4000]}
\"\"\"

Respond with ONLY valid JSON, no markdown fences.
"""
        return self._call_json(prompt)

    # ─────────────────────────────────────────────
    # INTERVIEW QUESTION GENERATION
    # ─────────────────────────────────────────────
    def generate_interview_questions(self, resume_text: str, level: str, job_role: str = "") -> dict:
        prompt = f"""
You are an experienced technical interviewer.
Based on the resume, generate interview questions for a {level} level candidate{' applying for ' + job_role if job_role else ''}.

Return a JSON object with EXACTLY these keys:
{{
  "hr_questions": [<5 HR/behavioral questions>],
  "technical_questions": [<5 technical questions based on skills in resume>],
  "project_questions": [<5 questions about projects mentioned in resume>],
  "level": "{level}",
  "tips": [<3 interview tips specific to this candidate's profile>]
}}

Resume:
\"\"\"
{resume_text[:3000]}
\"\"\"

Respond with ONLY valid JSON, no markdown fences.
"""
        return self._call_json(prompt)

    # ─────────────────────────────────────────────
    # MOCK INTERVIEW EVALUATION
    # ─────────────────────────────────────────────
    def evaluate_answer(self, question: str, user_answer: str, resume_text: str) -> dict:
        prompt = f"""
You are a strict but fair interview evaluator.
Evaluate the candidate's answer to the interview question.

Return a JSON object with EXACTLY these keys:
{{
  "score": <integer 1-10>,
  "feedback": "<detailed 2-3 sentence feedback on the answer>",
  "strengths": [<2-3 things done well in the answer>],
  "improvements": [<2-3 specific areas to improve>],
  "suggested_answer": "<a model answer that would score 9-10 for this question>",
  "keywords_used": [<important keywords the candidate used>],
  "keywords_missed": [<important keywords the candidate missed>]
}}

Interview Question: {question}

Candidate's Answer: {user_answer}

Candidate's Resume Context:
\"\"\"
{resume_text[:1500]}
\"\"\"

Respond with ONLY valid JSON, no markdown fences.
"""
        return self._call_json(prompt)

    # ─────────────────────────────────────────────
    # LEARNING ROADMAP
    # ─────────────────────────────────────────────
    def generate_roadmap(self, missing_skills: list, current_skills: list, target_role: str = "") -> dict:
        skills_str = ", ".join(missing_skills[:15]) if missing_skills else "general software development skills"
        current_str = ", ".join(current_skills[:15]) if current_skills else "basic programming"
        prompt = f"""
You are a senior learning and development expert.
Create a detailed 30-day learning roadmap for someone who currently knows [{current_str}] 
and needs to learn [{skills_str}]{' to become a ' + target_role if target_role else ''}.

Return a JSON object with EXACTLY these keys:
{{
  "target_role": "{target_role or 'Software Developer'}",
  "total_days": 30,
  "weekly_milestones": [
    {{"week": 1, "theme": "<theme>", "goals": [<3-4 goals>], "topics": [<topics>], "hours_per_day": <int>}},
    {{"week": 2, "theme": "<theme>", "goals": [<3-4 goals>], "topics": [<topics>], "hours_per_day": <int>}},
    {{"week": 3, "theme": "<theme>", "goals": [<3-4 goals>], "topics": [<topics>], "hours_per_day": <int>}},
    {{"week": 4, "theme": "<theme>", "goals": [<3-4 goals>], "topics": [<topics>], "hours_per_day": <int>}}
  ],
  "priority_topics": [<top 5 most important topics to master>],
  "resources": [
    {{"topic": "<topic>", "type": "<book/course/video/docs>", "name": "<resource name>", "url_hint": "<website or platform>"}}
  ],
  "daily_schedule": "<suggested daily study schedule in a few sentences>",
  "success_metrics": [<3-4 measurable outcomes after 30 days>]
}}

Respond with ONLY valid JSON, no markdown fences.
"""
        return self._call_json(prompt)

    # ─────────────────────────────────────────────
    # NEXT INTERVIEW QUESTION (mock interview flow)
    # ─────────────────────────────────────────────
    def get_next_question(self, resume_text: str, asked_questions: list, level: str) -> str:
        asked = "\n".join(f"- {q}" for q in asked_questions) if asked_questions else "None yet"
        prompt = f"""
You are an interviewer conducting a {level}-level job interview.
Based on the candidate's resume, generate the NEXT interview question.
Do NOT repeat any of the already-asked questions.

Already asked:
{asked}

Resume:
\"\"\"
{resume_text[:2000]}
\"\"\"

Return ONLY the question text, nothing else. No numbering, no explanation.
"""
        return self._call(prompt).strip()
