"""
chart_utils.py – Reusable Plotly chart builders for the AI Career Assistant.
"""

import plotly.graph_objects as go
import plotly.express as px
import pandas as pd


# ─── Color palette ────────────────────────────────────────────────
COLORS = {
    "primary": "#6C63FF",
    "secondary": "#48CAE4",
    "success": "#06D6A0",
    "warning": "#FFD166",
    "danger": "#EF476F",
    "dark": "#1A1A2E",
    "light": "#F8F9FA",
}

CHART_BG = "rgba(0,0,0,0)"
GRID_COLOR = "rgba(255,255,255,0.08)"
FONT_COLOR = "#E0E0E0"


def ats_gauge(score: int) -> go.Figure:
    """Gauge chart for ATS score."""
    color = COLORS["danger"] if score < 40 else COLORS["warning"] if score < 70 else COLORS["success"]
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=score,
        delta={"reference": 70, "increasing": {"color": COLORS["success"]},
               "decreasing": {"color": COLORS["danger"]}},
        title={"text": "ATS Score", "font": {"size": 18, "color": FONT_COLOR}},
        number={"font": {"size": 48, "color": color}},
        gauge={
            "axis": {"range": [0, 100], "tickwidth": 1, "tickcolor": FONT_COLOR,
                     "tickfont": {"color": FONT_COLOR}},
            "bar": {"color": color, "thickness": 0.25},
            "bgcolor": "rgba(255,255,255,0.05)",
            "borderwidth": 0,
            "steps": [
                {"range": [0, 40], "color": "rgba(239,71,111,0.15)"},
                {"range": [40, 70], "color": "rgba(255,209,102,0.15)"},
                {"range": [70, 100], "color": "rgba(6,214,160,0.15)"},
            ],
            "threshold": {
                "line": {"color": "white", "width": 2},
                "thickness": 0.75,
                "value": 70,
            },
        },
    ))
    fig.update_layout(
        paper_bgcolor=CHART_BG,
        plot_bgcolor=CHART_BG,
        font={"color": FONT_COLOR},
        height=280,
        margin=dict(l=20, r=20, t=40, b=20),
    )
    return fig


def section_scores_bar(section_scores: dict) -> go.Figure:
    """Horizontal bar chart of resume section scores."""
    sections = list(section_scores.keys())
    scores = list(section_scores.values())
    colors = [
        COLORS["danger"] if s < 40 else COLORS["warning"] if s < 70 else COLORS["success"]
        for s in scores
    ]

    fig = go.Figure(go.Bar(
        x=scores,
        y=sections,
        orientation="h",
        marker=dict(color=colors, line=dict(width=0)),
        text=[f"{s}%" for s in scores],
        textposition="outside",
        textfont={"color": FONT_COLOR, "size": 12},
    ))
    fig.update_layout(
        paper_bgcolor=CHART_BG,
        plot_bgcolor=CHART_BG,
        font={"color": FONT_COLOR},
        xaxis=dict(range=[0, 115], gridcolor=GRID_COLOR, tickfont={"color": FONT_COLOR},
                   zeroline=False),
        yaxis=dict(gridcolor=GRID_COLOR, tickfont={"color": FONT_COLOR, "size": 13}),
        height=320,
        margin=dict(l=10, r=60, t=20, b=20),
        title=dict(text="Section Scores", font={"size": 16, "color": FONT_COLOR}, x=0),
    )
    return fig


def skills_distribution(skills: list) -> go.Figure:
    """Treemap / bubble chart of extracted skills by category."""
    categories = {
        "Languages": ["Python", "Java", "JavaScript", "TypeScript", "C++", "C#", "Go",
                      "Ruby", "PHP", "Swift", "Kotlin", "R", "Scala", "Dart", "C", "MATLAB"],
        "Web": ["HTML", "CSS", "React", "Angular", "Vue", "Node.js", "Express",
                "Django", "Flask", "FastAPI", "Next.js", "Bootstrap", "Tailwind", "Svelte", "Nuxt"],
        "Data/ML": ["TensorFlow", "PyTorch", "Keras", "Scikit-learn", "Pandas", "NumPy",
                    "Machine Learning", "Deep Learning", "NLP", "Data Science", "LLM",
                    "LangChain", "OpenCV", "Hugging Face", "Plotly", "Tableau", "Power BI"],
        "Cloud/DevOps": ["AWS", "Azure", "GCP", "Docker", "Kubernetes", "CI/CD",
                         "Jenkins", "Terraform", "Linux", "Bash", "Nginx", "GitHub Actions"],
        "Databases": ["MySQL", "PostgreSQL", "MongoDB", "Redis", "SQLite", "SQL",
                      "NoSQL", "Oracle", "Firebase", "DynamoDB", "Elasticsearch"],
        "Tools": ["Git", "GitHub", "GitLab", "Jira", "Figma", "Postman",
                  "VS Code", "Jupyter", "Confluence", "Agile", "Scrum"],
    }

    rows = []
    for skill in skills:
        cat = "Other"
        for c, kws in categories.items():
            if skill in kws:
                cat = c
                break
        rows.append({"Skill": skill, "Category": cat, "Count": 1})

    if not rows:
        fig = go.Figure()
        fig.add_annotation(text="No skills found", x=0.5, y=0.5, showarrow=False,
                           font={"color": FONT_COLOR, "size": 16})
        fig.update_layout(paper_bgcolor=CHART_BG, plot_bgcolor=CHART_BG,
                          height=300, margin=dict(l=20, r=20, t=20, b=20))
        return fig

    df = pd.DataFrame(rows)
    cat_counts = df.groupby("Category").size().reset_index(name="Count")

    palette = [COLORS["primary"], COLORS["secondary"], COLORS["success"],
               COLORS["warning"], COLORS["danger"], "#A8DADC", "#E9C46A"]
    fig = px.pie(
        cat_counts,
        names="Category",
        values="Count",
        color_discrete_sequence=palette,
        hole=0.45,
    )
    fig.update_traces(textinfo="label+percent", textfont_size=12,
                      marker=dict(line=dict(color="#1A1A2E", width=2)))
    fig.update_layout(
        paper_bgcolor=CHART_BG,
        plot_bgcolor=CHART_BG,
        font={"color": FONT_COLOR},
        height=320,
        legend=dict(font={"color": FONT_COLOR}, bgcolor="rgba(0,0,0,0)"),
        margin=dict(l=20, r=20, t=20, b=20),
        title=dict(text="Skills by Category", font={"size": 16, "color": FONT_COLOR}, x=0),
    )
    return fig


def jd_match_gauge(score: int) -> go.Figure:
    """Gauge for JD match score."""
    color = COLORS["danger"] if score < 40 else COLORS["warning"] if score < 70 else COLORS["success"]
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        title={"text": "JD Match Score", "font": {"size": 18, "color": FONT_COLOR}},
        number={"font": {"size": 48, "color": color}, "suffix": "%"},
        gauge={
            "axis": {"range": [0, 100], "tickcolor": FONT_COLOR,
                     "tickfont": {"color": FONT_COLOR}},
            "bar": {"color": color, "thickness": 0.3},
            "bgcolor": "rgba(255,255,255,0.05)",
            "borderwidth": 0,
            "steps": [
                {"range": [0, 40], "color": "rgba(239,71,111,0.15)"},
                {"range": [40, 70], "color": "rgba(255,209,102,0.15)"},
                {"range": [70, 100], "color": "rgba(6,214,160,0.15)"},
            ],
        },
    ))
    fig.update_layout(
        paper_bgcolor=CHART_BG,
        plot_bgcolor=CHART_BG,
        font={"color": FONT_COLOR},
        height=280,
        margin=dict(l=20, r=20, t=40, b=20),
    )
    return fig


def skills_overlap_bar(matching: list, missing: list) -> go.Figure:
    """Grouped bar chart of matching vs missing skills."""
    categories = ["Matching Skills", "Missing Skills"]
    values = [len(matching), len(missing)]
    colors = [COLORS["success"], COLORS["danger"]]

    fig = go.Figure(go.Bar(
        x=categories,
        y=values,
        marker=dict(color=colors, line=dict(width=0)),
        text=values,
        textposition="outside",
        textfont={"color": FONT_COLOR, "size": 14},
        width=0.4,
    ))
    fig.update_layout(
        paper_bgcolor=CHART_BG,
        plot_bgcolor=CHART_BG,
        font={"color": FONT_COLOR},
        xaxis=dict(gridcolor=GRID_COLOR, tickfont={"color": FONT_COLOR, "size": 14}),
        yaxis=dict(gridcolor=GRID_COLOR, tickfont={"color": FONT_COLOR}, zeroline=False),
        height=280,
        margin=dict(l=20, r=20, t=30, b=20),
        title=dict(text="Skills Analysis", font={"size": 16, "color": FONT_COLOR}, x=0),
    )
    return fig


def interview_score_history(history: list) -> go.Figure:
    """Line chart of mock interview scores over time."""
    if not history:
        return go.Figure()
    nums = list(range(1, len(history) + 1))
    scores = [h.get("score", 0) for h in history]

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=nums,
        y=scores,
        mode="lines+markers+text",
        line=dict(color=COLORS["primary"], width=3),
        marker=dict(color=COLORS["secondary"], size=10, line=dict(color="white", width=2)),
        text=[str(s) for s in scores],
        textposition="top center",
        textfont={"color": FONT_COLOR},
        fill="tozeroy",
        fillcolor="rgba(108,99,255,0.12)",
    ))
    fig.update_layout(
        paper_bgcolor=CHART_BG,
        plot_bgcolor=CHART_BG,
        font={"color": FONT_COLOR},
        xaxis=dict(title="Question #", gridcolor=GRID_COLOR, tickfont={"color": FONT_COLOR},
                   dtick=1),
        yaxis=dict(title="Score (/ 10)", range=[0, 11], gridcolor=GRID_COLOR,
                   tickfont={"color": FONT_COLOR}),
        height=300,
        margin=dict(l=20, r=20, t=30, b=40),
        title=dict(text="Interview Performance History", font={"size": 16, "color": FONT_COLOR}, x=0),
    )
    return fig


def roadmap_timeline(weeks: list) -> go.Figure:
    """Gantt-style timeline for the 30-day roadmap."""
    rows = []
    for w in weeks:
        week_num = w.get("week", 1)
        theme = w.get("theme", f"Week {week_num}")
        start = (week_num - 1) * 7
        end = week_num * 7
        rows.append(dict(Task=f"Week {week_num}: {theme}", Start=start, Finish=end,
                         Resource=f"Week {week_num}"))

    colors_list = [COLORS["primary"], COLORS["secondary"], COLORS["success"], COLORS["warning"]]
    fig = go.Figure()
    for i, row in enumerate(rows):
        fig.add_trace(go.Bar(
            x=[row["Finish"] - row["Start"]],
            y=[row["Task"]],
            base=row["Start"],
            orientation="h",
            marker_color=colors_list[i % len(colors_list)],
            name=row["Task"],
            showlegend=False,
            text=f"Days {row['Start']+1}-{row['Finish']}",
            textposition="inside",
            textfont={"color": "white", "size": 11},
        ))
    fig.update_layout(
        paper_bgcolor=CHART_BG,
        plot_bgcolor=CHART_BG,
        font={"color": FONT_COLOR},
        xaxis=dict(title="Day", range=[0, 30], gridcolor=GRID_COLOR,
                   tickfont={"color": FONT_COLOR}),
        yaxis=dict(gridcolor=GRID_COLOR, tickfont={"color": FONT_COLOR, "size": 12}),
        height=280,
        margin=dict(l=10, r=20, t=30, b=40),
        title=dict(text="30-Day Learning Roadmap", font={"size": 16, "color": FONT_COLOR}, x=0),
        barmode="overlay",
    )
    return fig
