"""
ResumeParser: Extracts structured information from PDF and DOCX resumes.
Uses heuristic regex + keyword matching (no external NLP library needed).
"""

import re
import io
from dataclasses import dataclass, field
from typing import Optional
import pypdf
from docx import Document


@dataclass
class ParsedResume:
    raw_text: str = ""
    name: str = ""
    email: str = ""
    phone: str = ""
    linkedin: str = ""
    github: str = ""
    skills: list = field(default_factory=list)
    education: list = field(default_factory=list)
    experience: list = field(default_factory=list)
    projects: list = field(default_factory=list)
    summary: str = ""

    def to_dict(self) -> dict:
        return {
            "Name": self.name,
            "Email": self.email,
            "Phone": self.phone,
            "LinkedIn": self.linkedin,
            "GitHub": self.github,
            "Skills": self.skills,
            "Education": self.education,
            "Experience": self.experience,
            "Projects": self.projects,
            "Summary": self.summary,
        }


class ResumeParser:
    """Parse PDF or DOCX resume files into structured data."""

    SKILL_KEYWORDS = [
        # Languages
        "Python", "Java", "JavaScript", "TypeScript", "C++", "C#", "Go", "Rust",
        "Ruby", "PHP", "Swift", "Kotlin", "R", "MATLAB", "Scala", "Dart", "C",
        # Web
        "HTML", "CSS", "React", "Angular", "Vue", "Node.js", "Express", "Django",
        "Flask", "FastAPI", "Next.js", "Nuxt", "Svelte", "Bootstrap", "Tailwind",
        # Data / ML
        "TensorFlow", "PyTorch", "Keras", "Scikit-learn", "Pandas", "NumPy",
        "Matplotlib", "Seaborn", "Plotly", "OpenCV", "NLTK", "SpaCy", "Hugging Face",
        "LangChain", "LLM", "NLP", "Computer Vision", "Deep Learning", "Machine Learning",
        "Data Science", "Data Analysis", "Power BI", "Tableau",
        # Cloud / DevOps
        "AWS", "Azure", "GCP", "Docker", "Kubernetes", "CI/CD", "Jenkins", "GitHub Actions",
        "Terraform", "Ansible", "Linux", "Bash", "Shell", "Nginx",
        # Databases
        "MySQL", "PostgreSQL", "MongoDB", "Redis", "SQLite", "Oracle", "Cassandra",
        "DynamoDB", "Firebase", "Elasticsearch", "SQL", "NoSQL",
        # Tools
        "Git", "GitHub", "GitLab", "Bitbucket", "Jira", "Confluence", "Figma",
        "Postman", "VS Code", "IntelliJ", "Eclipse", "Jupyter",
        # Concepts
        "REST API", "GraphQL", "Microservices", "Agile", "Scrum", "OOP",
        "Data Structures", "Algorithms", "System Design",
    ]

    SECTION_HEADERS = {
        "summary": ["summary", "objective", "profile", "about", "overview"],
        "experience": ["experience", "work experience", "employment", "work history", "professional experience"],
        "education": ["education", "academic", "qualification", "degree"],
        "skills": ["skills", "technical skills", "core competencies", "technologies", "expertise"],
        "projects": ["projects", "personal projects", "academic projects", "key projects"],
    }

    @classmethod
    def extract_text_from_pdf(cls, file_bytes: bytes) -> str:
        try:
            reader = pypdf.PdfReader(io.BytesIO(file_bytes))
            pages = [page.extract_text() or "" for page in reader.pages]
            return "\n".join(pages)
        except Exception as e:
            return f"Error reading PDF: {e}"

    @classmethod
    def extract_text_from_docx(cls, file_bytes: bytes) -> str:
        try:
            doc = Document(io.BytesIO(file_bytes))
            paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
            return "\n".join(paragraphs)
        except Exception as e:
            return f"Error reading DOCX: {e}"

    @classmethod
    def parse(cls, file_bytes: bytes, file_type: str) -> ParsedResume:
        if file_type == "pdf":
            text = cls.extract_text_from_pdf(file_bytes)
        elif file_type in ("docx", "doc"):
            text = cls.extract_text_from_docx(file_bytes)
        else:
            text = file_bytes.decode("utf-8", errors="ignore")

        result = ParsedResume(raw_text=text)
        result.email = cls._extract_email(text)
        result.phone = cls._extract_phone(text)
        result.linkedin = cls._extract_linkedin(text)
        result.github = cls._extract_github(text)
        result.name = cls._extract_name(text)
        result.skills = cls._extract_skills(text)
        result.education = cls._extract_section(text, "education")
        result.experience = cls._extract_section(text, "experience")
        result.projects = cls._extract_section(text, "projects")
        result.summary = cls._extract_summary(text)
        return result

    @classmethod
    def _extract_email(cls, text: str) -> str:
        match = re.search(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}", text)
        return match.group(0) if match else ""

    @classmethod
    def _extract_phone(cls, text: str) -> str:
        patterns = [
            r"\+?\d[\d\s\-().]{8,14}\d",
            r"\(?\d{3}\)?[\s.\-]?\d{3}[\s.\-]?\d{4}",
        ]
        for p in patterns:
            match = re.search(p, text)
            if match:
                return match.group(0).strip()
        return ""

    @classmethod
    def _extract_linkedin(cls, text: str) -> str:
        match = re.search(r"linkedin\.com/in/[\w\-]+", text, re.IGNORECASE)
        return match.group(0) if match else ""

    @classmethod
    def _extract_github(cls, text: str) -> str:
        match = re.search(r"github\.com/[\w\-]+", text, re.IGNORECASE)
        return match.group(0) if match else ""

    @classmethod
    def _extract_name(cls, text: str) -> str:
        lines = [l.strip() for l in text.splitlines() if l.strip()]
        for line in lines[:5]:
            # Likely a name: 2-4 words, mostly alpha, no special chars
            if re.match(r"^[A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,3}$", line):
                return line
        return lines[0] if lines else "Unknown"

    @classmethod
    def _extract_skills(cls, text: str) -> list:
        found = []
        text_lower = text.lower()
        for skill in cls.SKILL_KEYWORDS:
            # match whole word (case-insensitive)
            if re.search(r"\b" + re.escape(skill.lower()) + r"\b", text_lower):
                found.append(skill)
        return sorted(set(found))

    @classmethod
    def _extract_section(cls, text: str, section: str) -> list:
        headers = cls.SECTION_HEADERS.get(section, [])
        lines = text.splitlines()
        in_section = False
        section_lines = []
        all_headers_flat = [h for hs in cls.SECTION_HEADERS.values() for h in hs]

        for line in lines:
            line_lower = line.strip().lower()
            if any(h == line_lower or line_lower.startswith(h) for h in headers):
                in_section = True
                continue
            if in_section:
                # Stop if we hit another known section header
                if any(h == line_lower or line_lower.startswith(h) for h in all_headers_flat
                       if h not in headers):
                    break
                if line.strip():
                    section_lines.append(line.strip())

        # Return as list of non-empty items, max 10
        return [l for l in section_lines if l][:10]

    @classmethod
    def _extract_summary(cls, text: str) -> str:
        lines = cls._extract_section(text, "summary")
        return " ".join(lines[:3]) if lines else ""
