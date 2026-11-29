"""
CHRIST University — Student Skill-Gap & Placement Readiness Dashboard.

Descriptive dashboard built with Streamlit, Pandas, NumPy, and Matplotlib.
Run with:
    streamlit run app.py
"""
import base64
import html
import random
from datetime import date, datetime
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # Use non-interactive backend so charts render cleanly in Streamlit
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Patch
from matplotlib.ticker import FuncFormatter

DATA_DIR = Path(__file__).parent
LOGO_PATH = DATA_DIR / "assets" / "christ_logo.png"
STUDENTS_FILE = DATA_DIR / "students.csv"
SKILLS_FILE = DATA_DIR / "student_skills.csv"
JOBS_FILE = DATA_DIR / "job_skills.csv"
TRENDS_FILE = DATA_DIR / "skill_trends.csv"

LIVE_PREFIX = "S9"
LIVE_CITIES = ["Bangalore", "Pune", "Delhi NCR", "Hyderabad", "Chennai"]

st.set_page_config(
    page_title="CHRIST University | Student Skill-Gap Dashboard",
    page_icon=str(LOGO_PATH) if LOGO_PATH.exists() else "📊",
    layout="wide",
)

# ----------------------------------------------------------------------------
# Single Theme Palette & Matplotlib Styling
# ----------------------------------------------------------------------------
# One main theme colour (blue #2a78d6) and its lighter/darker shades
THEME = "#2a78d6"
THEME_DARK = "#104281"
THEME_MID = "#1e5db0"
THEME_LIGHT = "#8fbcf2"
THEME_PALE = "#eef4fc"
THEME_BORDER = "#cde2fb"
INK = "#14161a"
MUTED = "#6b7280"
GRID = "#e5e7eb"

LEVEL_COLORS = ["#cde2fb", "#9ec5f4", "#5598e7", "#256abf", "#104281"]
LEVEL_NAMES = ["1 Beginner", "2 Basic", "3 Working", "4 Advanced", "5 Expert"]
CATEGORY_COLORS = {
    "Programming": "#104281",
    "Data & Analytics": "#256abf",
    "Tools & Cloud": "#3987e5",
    "Domain": "#7fb2ef",
    "Soft Skills": "#b9d5f6",
}
LINE_COLORS = ["#0b2f5e", "#104281", "#256abf", "#3987e5", "#5598e7", "#7fb2ef"]
LINE_STYLES = ["-", "--", ":", "-.", (0, (5, 1)), (0, (3, 1, 1, 1, 1, 1))]

plt.rcParams.update({
    "font.size": 10,
    "figure.facecolor": "none",
    "axes.facecolor": "none",
    "axes.edgecolor": GRID,
    "axes.labelcolor": MUTED,
    "xtick.color": "#374151",
    "ytick.color": "#374151",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.color": GRID,
    "grid.linewidth": 0.8,
    "axes.axisbelow": True,
})

st.markdown(
    f"""
    <style>
    .block-container, [data-testid="stMainBlockContainer"] {{
        padding-top: 2.2rem;
        padding-left: 1.5rem;
        padding-right: 1.5rem;
        max-width: 100% !important;
        width: 100%;
    }}
    footer {{visibility: hidden;}}
    [data-testid="stAppDeployButton"], .stDeployButton {{display: none;}}
    [data-testid="stSidebar"] {{border-right: 1px solid {GRID};}}

    /* Top Title Banner with CHRIST Logo */
    .title-banner {{
        background: #ffffff;
        border: 1px solid {GRID};
        border-top: 4px solid {THEME};
        border-radius: 14px;
        padding: 16px 22px;
        margin-bottom: 0.9rem;
        display: flex;
        align-items: center;
        gap: 20px;
        flex-wrap: wrap;
        box-shadow: 0 1px 3px rgba(16, 66, 129, 0.05);
    }}
    .title-logo {{
        height: 58px;
        width: auto;
        max-width: 100%;
        flex-shrink: 0;
    }}
    .title-divider {{
        width: 1px;
        height: 48px;
        background: {GRID};
        flex-shrink: 0;
    }}
    .app-title {{
        font-size: 1.75rem;
        font-weight: 700;
        letter-spacing: -0.02em;
        margin: 0;
        color: {THEME_DARK};
        line-height: 1.2;
    }}
    .app-sub {{
        color: {MUTED};
        margin: 0.25rem 0 0 0;
        font-size: 0.95rem;
    }}

    /* KPI Cards */
    .kpi {{
        background: #ffffff;
        border: 1px solid {GRID};
        border-top: 3px solid {THEME};
        border-radius: 12px;
        padding: 13px 15px;
        min-height: 112px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        box-shadow: 0 1px 2px rgba(16, 66, 129, 0.04);
    }}
    .kpi-l {{
        font-size: 0.72rem;
        font-weight: 600;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        color: {MUTED};
    }}
    .kpi-v {{
        font-size: 1.8rem;
        font-weight: 700;
        letter-spacing: -0.02em;
        margin: 4px 0 2px 0;
        color: {INK};
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }}
    .kpi-v.small {{font-size: 1.15rem; padding: 0.35rem 0 0.25rem 0;}}
    .kpi-pill {{
        display: inline-flex;
        align-items: center;
        gap: 4px;
        border-radius: 999px;
        padding: 3px 10px;
        margin-top: 2px;
        font-size: 0.78rem;
        font-weight: 600;
        line-height: 1.25;
        background: #f3f4f6;
        color: #4b5563;
    }}
    .kpi-pill.up {{
        background: {THEME_PALE};
        color: {THEME_DARK};
        border: 1px solid {THEME_BORDER};
    }}
    .kpi-pill.down {{
        background: #f1f3f5;
        color: #374151;
        border: 1px solid {GRID};
    }}
    .kpi-pill.flat {{
        background: #f3f4f6;
        color: #4b5563;
        border: 1px solid {GRID};
    }}

    /* Chart Card Titles & Takeaways */
    .card-title {{font-weight: 650; font-size: 1rem; margin: 0; color: {INK};}}
    .card-sub {{color: {MUTED}; font-size: 0.82rem; margin: 0.1rem 0 0.5rem 0;}}
    .takeaway {{
        background: {THEME_PALE};
        border-left: 3px solid {THEME};
        border-radius: 0 8px 8px 0;
        padding: 7px 11px;
        margin-top: 0.45rem;
        font-size: 0.83rem;
        color: {INK};
        line-height: 1.35;
    }}

    /* Live Feed Badge & Counter */
    .live-header {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
        flex-wrap: wrap;
        margin-bottom: 0.35rem;
    }}
    .live-badge {{
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: {THEME_PALE};
        border: 1px solid {THEME_BORDER};
        color: {THEME_DARK};
        border-radius: 999px;
        padding: 3px 11px;
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.03em;
    }}
    .live-dot {{
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: {THEME};
        display: inline-block;
    }}
    .live-counter {{
        font-size: 0.88rem;
        font-weight: 600;
        color: {THEME_DARK};
    }}

    /* Single-theme Tabs */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 6px;
        border-bottom: 1px solid {GRID};
    }}
    .stTabs [data-baseweb="tab"] {{
        font-weight: 500;
        color: {MUTED};
        padding: 8px 14px;
    }}
    .stTabs [aria-selected="true"] {{
        color: {THEME_DARK} !important;
        font-weight: 600;
    }}
    .stTabs [data-baseweb="tab-highlight"] {{
        background-color: {THEME} !important;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


# ----------------------------------------------------------------------------
# Data Loading
# ----------------------------------------------------------------------------
@st.cache_data
def load_data():
    """Read the four CSV datasets into DataFrames (cached until cleared)."""
    students = pd.read_csv(STUDENTS_FILE)
    skills = pd.read_csv(SKILLS_FILE)
    jobs = pd.read_csv(JOBS_FILE)
    trends = pd.read_csv(TRENDS_FILE)
    return students, skills, jobs, trends


needed = [STUDENTS_FILE, SKILLS_FILE, JOBS_FILE, TRENDS_FILE]
if not all(f.exists() for f in needed):
    st.error("Required CSV data files are missing in the application directory.")
    st.stop()

students, skills, jobs, trends = load_data()

# Join student metadata (department, batch year, semester, target role) onto skill rows
skills_full = skills.merge(
    students[["student_id", "department", "batch_year", "semester", "target_role"]],
    on="student_id",
)
ALL_SKILLS = sorted(skills["skill"].unique())

# Map each skill name to its category (combine student_skills and job_skills for safety)
SKILL_CATEGORY = (
    pd.concat(
        [
            skills[["skill", "skill_category"]],
            jobs[["skill", "skill_category"]],
        ],
        ignore_index=True,
    )
    .drop_duplicates("skill")
    .set_index("skill")["skill_category"]
    .to_dict()
)


# ----------------------------------------------------------------------------
# Helper Functions
# ----------------------------------------------------------------------------
def supply_pct(frame, n_students, level):
    """Percentage of students who know each skill at or above the chosen level."""
    known = frame[frame["proficiency_level"] >= level].groupby("skill")["student_id"].nunique()
    return (known / max(n_students, 1) * 100).reindex(ALL_SKILLS).fillna(0)


def role_match(role_jobs, supply):
    """Percentage of employer demand covered by student skills (0-100)."""
    demand = role_jobs["demand_pct"].to_numpy()
    have = supply.reindex(role_jobs["skill"]).to_numpy()
    return float(np.minimum(have, demand).sum() / max(demand.sum(), 1e-9) * 100)


def month_name(m):
    """Format 'YYYY-MM' as 'Mon YYYY'."""
    return pd.Period(m, freq="M").strftime("%b %Y")


def show(fig):
    """Render a Matplotlib figure in Streamlit and free its memory."""
    width, height = fig.get_size_inches()
    if width < 8:
        fig.set_size_inches(width * 0.8, height * 0.8)
    st.pyplot(fig)
    plt.close(fig)


def percent_axis(axis):
    axis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}%"))


def hbar(labels, values, colors=THEME, size=(7, 4), fmt="{:.0f}%", xmin=0, xmax=None, percent=True):
    """Horizontal bar chart sorted descending top-to-bottom with value labels."""
    labels, values = list(labels), list(values)
    order = np.argsort(values)
    labels = [labels[i] for i in order]
    values = [values[i] for i in order]
    if not isinstance(colors, str):
        colors = [colors[i] for i in order]
    fig, ax = plt.subplots(figsize=size)
    bars = ax.barh(labels, values, color=colors, height=0.62)
    ax.bar_label(bars, labels=[fmt.format(v) for v in values], padding=4, fontsize=9, color=INK)
    top_x = xmax if xmax is not None else max(max(values) * 1.18, 1)
    ax.set_xlim(xmin, top_x)
    ax.grid(axis="y", visible=False)
    ax.tick_params(length=0)
    if percent:
        percent_axis(ax.xaxis)
    return fig, ax


def card_title(title, subtitle=""):
    st.markdown(
        f'<p class="card-title">{html.escape(title)}</p>'
        f'<p class="card-sub">{html.escape(subtitle)}</p>',
        unsafe_allow_html=True,
    )


def takeaway(text):
    st.markdown(
        f'<div class="takeaway">{html.escape(text)}</div>',
        unsafe_allow_html=True,
    )


def kpi(label, value, pill_text, direction="flat", small=False):
    cls = "kpi-v small" if small else "kpi-v"
    arrow = {"up": "↑", "down": "↓", "flat": "→"}.get(direction, "→")
    pill_cls = direction if direction in ("up", "down", "flat") else "flat"
    safe_label = html.escape(str(label))
    safe_value = html.escape(str(value))
    safe_pill = html.escape(str(pill_text))
    return (
        f'<div class="kpi">'
        f'  <div>'
        f'    <div class="kpi-l">{safe_label}</div>'
        f'    <div class="{cls}" title="{safe_value}">{safe_value}</div>'
        f'  </div>'
        f'  <div><span class="kpi-pill {pill_cls}">{arrow} {safe_pill}</span></div>'
        f'</div>'
    )


def next_live_student_id(students_df):
    """Create a unique live student ID such as S9001, S9002, etc."""
    existing_ids = set(students_df["student_id"].astype(str))
    used_numbers = [
        int(sid[len(LIVE_PREFIX):])
        for sid in existing_ids
        if sid.startswith(LIVE_PREFIX) and sid[len(LIVE_PREFIX):].isdigit()
    ]
    next_num = max(used_numbers, default=0) + 1
    candidate = f"{LIVE_PREFIX}{next_num:03d}"
    while candidate in existing_ids:
        next_num += 1
        candidate = f"{LIVE_PREFIX}{next_num:03d}"
    return candidate


def save_live_entry(department, batch_year, chosen_skills, proficiency_level, target_role):
    """Append one student row to students.csv and one row per skill to student_skills.csv."""
    current_students = pd.read_csv(STUDENTS_FILE)
    current_skills = pd.read_csv(SKILLS_FILE)

    new_id = next_live_student_id(current_students)
    today_str = date.today().isoformat()

    # Append the new student record using sensible defaults for semester and cgpa
    new_student_row = pd.DataFrame([{
        "student_id": new_id,
        "department": department,
        "batch_year": int(batch_year),
        "semester": 6,
        "cgpa": 7.5,
        "target_role": target_role,
    }])

    # Append one skill row per selected skill
    new_skill_rows = pd.DataFrame([
        {
            "student_id": new_id,
            "skill": skill_name,
            "skill_category": SKILL_CATEGORY.get(skill_name, "Other"),
            "proficiency_level": int(proficiency_level),
            "skill_source": "Self-learning",
            "last_updated": today_str,
        }
        for skill_name in chosen_skills
    ])

    updated_students = pd.concat([current_students, new_student_row], ignore_index=True)
    updated_skills = pd.concat([current_skills, new_skill_rows], ignore_index=True)

    updated_students.to_csv(STUDENTS_FILE, index=False)
    updated_skills.to_csv(SKILLS_FILE, index=False)
    return new_id


# ----------------------------------------------------------------------------
# Sidebar Filters, Reset Control & Live Student Skill Entry Form
# ----------------------------------------------------------------------------
all_depts = sorted(students["department"].unique().tolist())
all_years = sorted(students["batch_year"].unique().tolist())
all_roles = sorted(jobs["role"].unique().tolist())
default_role = "Data Analyst" if "Data Analyst" in all_roles else all_roles[0]
default_level = 3

if "filter_depts" not in st.session_state:
    st.session_state["filter_depts"] = list(all_depts)
if "filter_years" not in st.session_state:
    st.session_state["filter_years"] = list(all_years)
if "filter_role" not in st.session_state:
    st.session_state["filter_role"] = default_role
if "filter_level" not in st.session_state:
    st.session_state["filter_level"] = default_level


def reset_filters():
    st.session_state["filter_depts"] = list(all_depts)
    st.session_state["filter_years"] = list(all_years)
    st.session_state["filter_role"] = default_role
    st.session_state["filter_level"] = default_level


st.sidebar.markdown("### Filters")
sel_depts = st.sidebar.multiselect("Department", all_depts, key="filter_depts")
sel_years = st.sidebar.multiselect("Batch year", all_years, key="filter_years")
role = st.sidebar.selectbox("Target job role", all_roles, key="filter_role")
level = st.sidebar.slider(
    "Proficiency threshold (level)",
    1,
    5,
    key="filter_level",
    help="Skills are rated 1 (Beginner) to 5 (Expert). Students at or above this level count as proficient.",
)
st.sidebar.caption("Scale: 1 Beginner · 2 Basic · 3 Working · 4 Advanced · 5 Expert")
st.sidebar.button("Reset filters", on_click=reset_filters, width="stretch")

st.sidebar.divider()

# Feature 1: Live student skill entry form in the sidebar
st.sidebar.markdown("### Add your skills (live entry)")
live_entries_count = int(students["student_id"].astype(str).str.startswith(LIVE_PREFIX).sum())
st.sidebar.caption(f"Live entries added: **{live_entries_count}**")

# Show success message preserved across st.rerun()
if st.session_state.get("live_entry_success"):
    st.sidebar.success(st.session_state.pop("live_entry_success"))

with st.sidebar.form("live_skill_entry_form", clear_on_submit=True):
    entry_dept = st.selectbox("Department", all_depts)
    entry_year = st.selectbox("Batch year", all_years)
    entry_skills = st.multiselect("Skills", ALL_SKILLS, placeholder="Select one or more skills")
    entry_level = st.slider(
        "Proficiency level (1–5)",
        1,
        5,
        3,
        help="Applied to all selected skills for this student entry.",
    )
    submitted = st.form_submit_button("Add live entry", width="stretch")

if submitted:
    if not entry_skills:
        st.sidebar.warning("Please select at least one skill before submitting.")
    else:
        new_student_id = save_live_entry(entry_dept, entry_year, entry_skills, entry_level, role)
        st.session_state["live_entry_success"] = (
            f"Added {new_student_id} ({len(entry_skills)} skills) and updated dashboard."
        )
        # Clear cached CSV reads and rerun so all KPIs, charts, heatmap, and gap table refresh
        st.cache_data.clear()
        st.rerun()

st.sidebar.caption(
    "New entries are saved to the CSV files and shown instantly. "
    "On Streamlit Cloud, entries may reset when the app restarts."
)

# ----------------------------------------------------------------------------
# Top Heading with CHRIST Logo
# ----------------------------------------------------------------------------
logo_html = ""
if LOGO_PATH.exists():
    logo_b64 = base64.b64encode(LOGO_PATH.read_bytes()).decode()
    logo_html = (
        f'<img class="title-logo" src="data:image/png;base64,{logo_b64}" '
        f'alt="CHRIST (Deemed to be University)">'
        f'<div class="title-divider"></div>'
    )

st.markdown(
    f"""<div class="title-banner">
        {logo_html}
        <div>
            <h1 class="app-title">Student Skill-Gap Dashboard</h1>
            <p class="app-sub">Institutional overview of student skill readiness versus industry role demand.</p>
        </div>
    </div>""",
    unsafe_allow_html=True,
)

# Apply sidebar filters
S = students[students["department"].isin(sel_depts) & students["batch_year"].isin(sel_years)]
if S.empty:
    st.warning("No students match the selected filters. Select at least one department and batch year, or reset filters.")
    st.button("Reset filters", on_click=reset_filters, key="main_reset")
    st.stop()

F = skills_full[skills_full["student_id"].isin(S["student_id"])]
n = len(S)

# ----------------------------------------------------------------------------
# Core Calculations
# ----------------------------------------------------------------------------
supply = supply_pct(F, n, level)
role_jobs = jobs[jobs["role"] == role]
gap_df = role_jobs[["skill", "skill_category", "demand_pct"]].copy()
gap_df["supply_pct"] = gap_df["skill"].map(supply)
gap_df["gap"] = gap_df["demand_pct"] - gap_df["supply_pct"]
gap_df = gap_df.sort_values("gap", ascending=False).reset_index(drop=True)
gap_df["status"] = np.where(
    gap_df["gap"] >= 25,
    "Critical gap",
    np.where(gap_df["gap"] >= 10, "Moderate gap", "Covered"),
)
match_pct = role_match(role_jobs, supply)
top_demand = role_jobs.sort_values("demand_pct", ascending=False).iloc[0]
biggest_gap = gap_df.iloc[0]
best_covered = gap_df.iloc[-1]

# ----------------------------------------------------------------------------
# KPI Cards
# ----------------------------------------------------------------------------
skills_per = len(F) / n
campus_skills_per = len(skills) / max(len(students), 1)
diff_skills = skills_per - campus_skills_per
if diff_skills >= 0.05:
    skills_dir, skills_pill = "up", f"+{diff_skills:.1f} vs campus"
elif diff_skills <= -0.05:
    skills_dir, skills_pill = "down", f"{diff_skills:.1f} vs campus"
else:
    skills_dir, skills_pill = "flat", f"{campus_skills_per:.1f} campus avg"

avg_prof = F["proficiency_level"].mean() if not F.empty else 0.0
campus_avg_prof = float(skills["proficiency_level"].mean()) if not skills.empty else 0.0
diff_prof = avg_prof - campus_avg_prof
if diff_prof >= 0.05:
    prof_dir, prof_pill = "up", f"+{diff_prof:.1f} vs campus"
elif diff_prof <= -0.05:
    prof_dir, prof_pill = "down", f"{diff_prof:.1f} vs campus"
else:
    prof_dir, prof_pill = "flat", f"{avg_prof / 5 * 100:.0f}% of max"

share_pct = n / max(len(students), 1) * 100
if live_entries_count > 0:
    stud_dir, stud_pill = "up", f"{share_pct:.0f}% · +{live_entries_count} live"
elif share_pct >= 99.9:
    stud_dir, stud_pill = "up", f"{share_pct:.0f}% of campus"
else:
    stud_dir, stud_pill = "flat", f"{share_pct:.0f}% of campus"

n_covered_role = int((gap_df["gap"] < 10).sum())
match_dir = "up" if match_pct >= 50 else "down"
match_pill = f"{n_covered_role}/{len(gap_df)} skills covered"

if biggest_gap["gap"] > 0:
    gap_dir, gap_pill = "down", f"{biggest_gap['gap']:.0f} pts below"
else:
    gap_dir, gap_pill = "up", f"{abs(biggest_gap['gap']):.0f} pts surplus"

cols = st.columns(6)
cards = [
    kpi("Students profiled", f"{n:,}", stud_pill, direction=stud_dir),
    kpi("Skills per student", f"{skills_per:.1f}", skills_pill, direction=skills_dir),
    kpi("Avg proficiency", f"{avg_prof:.1f} / 5", prof_pill, direction=prof_dir),
    kpi("Role skill match", f"{match_pct:.0f}%", match_pill, direction=match_dir),
    kpi("Most in-demand", top_demand["skill"], f"{top_demand['demand_pct']:.0f}% demand", direction="up", small=True),
    kpi("Biggest skill gap", biggest_gap["skill"], gap_pill, direction=gap_dir, small=True),
]
for col, card_html in zip(cols, cards):
    col.markdown(card_html, unsafe_allow_html=True)

st.markdown("<div style='height: 0.5rem'></div>", unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# Tabs
# ----------------------------------------------------------------------------
tab_over, tab_gap, tab_dept, tab_trend, tab_data = st.tabs(
    ["Overview", "Skill gap", "Departments", "Job market trends", "Data"]
)

# ---------------------------- Overview --------------------------------------
with tab_over:
    left, right = st.columns([3, 2], gap="medium")

    with left.container(border=True):
        card_title("Skills students have", f"Share of students proficient at level {level} or above")
        fig, ax = hbar(supply.index, supply.values, size=(7.4, 6.2), xmax=112)
        show(fig)
        takeaway(
            f"{supply.idxmax()} has the broadest proficiency ({supply.max():.0f}%), "
            f"while {supply.idxmin()} has the lowest ({supply.min():.0f}%) at level {level}+."
        )

    with right.container(border=True):
        card_title("Skill categories", "Distribution of recorded skill entries")
        cat = F.groupby("skill_category").size().sort_values(ascending=False)
        fig, ax = plt.subplots(figsize=(4.9, 2.7))
        wedges, _, pct_texts = ax.pie(
            cat.values,
            colors=[CATEGORY_COLORS[c] for c in cat.index],
            startangle=90,
            counterclock=False,
            autopct="%1.0f%%",
            pctdistance=0.79,
            textprops=dict(fontsize=9),
            wedgeprops=dict(width=0.42, edgecolor="white", linewidth=2),
        )
        for text, c in zip(pct_texts, cat.index):
            text.set_color("#ffffff" if c in ("Programming", "Data & Analytics", "Tools & Cloud") else INK)
        ax.legend(wedges, cat.index, loc="center left", bbox_to_anchor=(1.0, 0.5), frameon=False, fontsize=9)
        show(fig)
        top_cat_pct = cat.iloc[0] / max(cat.sum(), 1) * 100
        second_cat_pct = cat.iloc[1] / max(cat.sum(), 1) * 100 if len(cat) > 1 else 0
        takeaway(
            f"{cat.index[0]} represents the largest share ({top_cat_pct:.0f}%), "
            f"followed by {cat.index[1]} ({second_cat_pct:.0f}%)."
            if len(cat) > 1
            else f"{cat.index[0]} accounts for {top_cat_pct:.0f}% of recorded skill entries."
        )

        st.markdown("<div style='height: 0.6rem'></div>", unsafe_allow_html=True)
        card_title("How students learned their skills", "Share of skill entries by learning source")
        src = F["skill_source"].value_counts(normalize=True).mul(100)
        fig, ax = hbar(src.index, src.values, size=(4.9, 2.5), xmax=max(src.values) * 1.25)
        show(fig)
        takeaway(
            f"{src.index[0]} is the primary learning channel, accounting for {src.iloc[0]:.0f}% of reported skills."
        )

    with st.container(border=True):
        card_title("Proficiency levels by category", "Share of students across proficiency tiers within each category")
        lv = F.groupby(["skill_category", "proficiency_level"]).size().unstack(fill_value=0)
        lv = lv.reindex(columns=[1, 2, 3, 4, 5], fill_value=0)
        lv = lv.div(lv.sum(axis=1), axis=0) * 100
        fig, ax = plt.subplots(figsize=(12.6, 3.0))
        left_edge = np.zeros(len(lv))
        for i, level_no in enumerate([1, 2, 3, 4, 5]):
            widths = lv[level_no].values
            ax.barh(
                lv.index,
                widths,
                left=left_edge,
                color=LEVEL_COLORS[i],
                edgecolor="white",
                linewidth=1.5,
                height=0.7,
                label=LEVEL_NAMES[i],
            )
            for y, (x0, w) in enumerate(zip(left_edge, widths)):
                if w >= 6:
                    ax.text(
                        x0 + w / 2,
                        y,
                        f"{w:.0f}%",
                        ha="center",
                        va="center",
                        fontsize=8.5,
                        color="#ffffff" if level_no >= 4 else INK,
                    )
            left_edge = left_edge + widths
        ax.set_xlim(0, 100)
        ax.invert_yaxis()
        ax.grid(False)
        ax.tick_params(length=0)
        percent_axis(ax.xaxis)
        ax.legend(ncol=5, loc="lower left", bbox_to_anchor=(0, 1.0), frameon=False, fontsize=9)
        show(fig)
        adv_share = lv[[4, 5]].sum(axis=1)
        takeaway(
            f"{adv_share.idxmax()} has the highest share of Advanced/Expert ratings ({adv_share.max():.0f}%), "
            f"while {adv_share.idxmin()} has the lowest ({adv_share.min():.0f}%)."
        )

# ---------------------------- Skill gap -------------------------------------
with tab_gap:
    st.caption(
        f"Comparing employer demand for **{role}** against student supply at level {level}+ "
        f"(Gap = demand minus supply in percentage points)."
    )
    left, right = st.columns(2, gap="medium")

    with left.container(border=True):
        card_title("Employer demand vs student supply", "Ordered from largest to smallest skill gap")
        x = np.arange(len(gap_df))
        fig, ax = plt.subplots(figsize=(6.4, 4.1))
        ax.bar(x - 0.2, gap_df["demand_pct"], width=0.4, color=THEME_LIGHT, label="Employer demand %")
        ax.bar(x + 0.2, gap_df["supply_pct"], width=0.4, color=THEME, label="Student supply %")
        ax.set_xticks(x)
        ax.set_xticklabels(gap_df["skill"], rotation=30, ha="right", fontsize=9)
        ax.set_ylim(0, 100)
        percent_axis(ax.yaxis)
        ax.grid(axis="x", visible=False)
        ax.tick_params(length=0)
        ax.legend(ncol=2, loc="lower left", bbox_to_anchor=(0, 1.0), frameon=False, fontsize=9)
        show(fig)
        takeaway(
            f"{biggest_gap['skill']} has the widest shortfall ({biggest_gap['gap']:.0f} pts), "
            f"whereas {best_covered['skill']} shows the strongest supply alignment ({best_covered['supply_pct']:.0f}% vs {best_covered['demand_pct']:.0f}% demand)."
            if biggest_gap["gap"] > 0
            else f"Student supply meets or exceeds employer demand across all {len(gap_df)} skills required for {role}."
        )

    with right.container(border=True):
        card_title("Skill gap ranking", "Thresholds: Critical ≥ 25 pts · Moderate 10–24 pts · Covered < 10 pts")
        table = gap_df.rename(columns={
            "skill": "Skill",
            "skill_category": "Category",
            "demand_pct": "Employer demand",
            "supply_pct": "Student supply",
            "gap": "Gap (pts)",
            "status": "Status",
        })
        st.dataframe(
            table,
            width="stretch",
            hide_index=True,
            height=315,
            column_config={
                "Employer demand": st.column_config.ProgressColumn(format="%.0f%%", min_value=0, max_value=100),
                "Student supply": st.column_config.ProgressColumn(format="%.0f%%", min_value=0, max_value=100),
                "Gap (pts)": st.column_config.NumberColumn(format="%.0f"),
            },
        )
        n_crit = int((gap_df["gap"] >= 25).sum())
        n_cov = int((gap_df["gap"] < 10).sum())
        takeaway(
            f"For {role}, {n_crit} of {len(gap_df)} required skills show a critical gap (25+ pts) and {n_cov} are adequately covered."
        )

    with st.container(border=True):
        card_title("Skill match for every role", "Role readiness comparison across filtered students (active role highlighted)")
        matches = [role_match(jobs[jobs["role"] == r], supply) for r in all_roles]
        bar_colors = [THEME if r == role else THEME_LIGHT for r in all_roles]
        fig, ax = hbar(all_roles, matches, colors=bar_colors, size=(12.6, 2.8), xmax=108)
        show(fig)
        role_scores = pd.Series(matches, index=all_roles)
        takeaway(
            f"Selected students align most closely with {role_scores.idxmax()} ({role_scores.max():.0f}% match) "
            f"and least with {role_scores.idxmin()} ({role_scores.min():.0f}%)."
        )

# ---------------------------- Departments -----------------------------------
with tab_dept:
    with st.container(border=True):
        card_title("Skill coverage by department", f"Percentage of students per department at level {level}+")
        rows = []
        for d in sel_depts:
            sd = S[S["department"] == d]
            if len(sd):
                s = supply_pct(F[F["student_id"].isin(sd["student_id"])], len(sd), level)
                rows.append(s.rename(d))
        heat = pd.DataFrame(rows)
        theme_cmap = LinearSegmentedColormap.from_list("theme_blue", [THEME_PALE, THEME_DARK])
        fig, ax = plt.subplots(figsize=(12.6, 4.2))
        image = ax.imshow(heat.values, cmap=theme_cmap, vmin=0, vmax=100, aspect="auto")
        ax.set_xticks(range(heat.shape[1]))
        ax.set_xticklabels(heat.columns, rotation=35, ha="right", fontsize=9)
        ax.set_yticks(range(heat.shape[0]))
        ax.set_yticklabels(heat.index)
        for i in range(heat.shape[0]):
            for j in range(heat.shape[1]):
                v = heat.values[i, j]
                ax.text(j, i, f"{v:.0f}", ha="center", va="center", fontsize=9, color="#ffffff" if v > 55 else INK)
        ax.grid(False)
        ax.set_xticks(np.arange(-0.5, heat.shape[1], 1), minor=True)
        ax.set_yticks(np.arange(-0.5, heat.shape[0], 1), minor=True)
        ax.grid(which="minor", color="#ffffff", linewidth=2)
        ax.tick_params(which="both", length=0)
        for side in ax.spines.values():
            side.set_visible(False)
        cbar = fig.colorbar(image, ax=ax, fraction=0.025, pad=0.01)
        cbar.ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}%"))
        cbar.outline.set_visible(False)
        show(fig)
        dept_avgs = heat.mean(axis=1)
        takeaway(
            f"{dept_avgs.idxmax()} leads overall coverage at {dept_avgs.max():.0f}% average across skills, "
            f"compared with {dept_avgs.idxmin()} ({dept_avgs.min():.0f}%)."
            if len(dept_avgs) > 1
            else f"{dept_avgs.index[0]} averages {dept_avgs.iloc[0]:.0f}% coverage across tracked skills."
        )

    left, right = st.columns(2, gap="medium")
    with left.container(border=True):
        card_title("Average skills per student", "Mean recorded skills by department")
        per = (F.groupby("department")["student_id"].count() / S.groupby("department").size()).dropna()
        fig, ax = hbar(per.index, per.values, size=(6.2, 3.4), fmt="{:.1f}", percent=False, xmax=max(per.values) * 1.2)
        show(fig)
        takeaway(
            f"{per.idxmax()} students average the most skills ({per.max():.1f}), "
            f"versus {per.idxmin()} ({per.min():.1f})."
            if len(per) > 1
            else f"{per.index[0]} students record an average of {per.iloc[0]:.1f} skills each."
        )

    with right.container(border=True):
        card_title("Top 5 skills in a department", "Select a department to inspect its highest-coverage skills")
        pick = st.selectbox("Department", sel_depts, label_visibility="collapsed")
        sd = S[S["department"] == pick]
        top5 = supply_pct(F[F["student_id"].isin(sd["student_id"])], len(sd), level).nlargest(5)
        fig, ax = hbar(top5.index, top5.values, size=(6.2, 2.9), xmax=112)
        show(fig)
        takeaway(
            f"In {pick}, {top5.index[0]} ({top5.iloc[0]:.0f}%) and {top5.index[1]} ({top5.iloc[1]:.0f}%) "
            f"lead student proficiency at level {level}+."
            if len(top5) >= 2
            else f"In {pick}, {top5.index[0]} leads at {top5.iloc[0]:.0f}%."
        )

# ---------------------------- Job market trends ------------------------------
# Feature 2: Auto-refreshing live job postings feed (refreshes only this card every 5s)
@st.fragment(run_every=5)
def render_live_job_feed():
    """Simulate 1 new job posting every 5 seconds and display the live feed table and skill chart."""
    if "live_feed_postings" not in st.session_state:
        st.session_state["live_feed_postings"] = []
    if "live_feed_total" not in st.session_state:
        st.session_state["live_feed_total"] = 0
    if "live_feed_skill_counts" not in st.session_state:
        st.session_state["live_feed_skill_counts"] = {}

    # Pick a random role from job_skills.csv, a skill required by that role, and a city
    sim_role = random.choice(all_roles)
    role_skill_list = jobs.loc[jobs["role"] == sim_role, "skill"].tolist()
    sim_skill = random.choice(role_skill_list) if role_skill_list else random.choice(ALL_SKILLS)
    sim_city = random.choice(LIVE_CITIES)
    sim_time = datetime.now().strftime("%H:%M:%S")

    new_posting = {
        "Time": sim_time,
        "Role": sim_role,
        "Skill": sim_skill,
        "City": sim_city,
    }

    # Keep only the latest 10 postings in the feed table, and track cumulative counts
    st.session_state["live_feed_postings"] = ([new_posting] + st.session_state["live_feed_postings"])[:10]
    st.session_state["live_feed_total"] += 1
    counts = st.session_state["live_feed_skill_counts"]
    counts[sim_skill] = counts.get(sim_skill, 0) + 1

    total_received = st.session_state["live_feed_total"]

    st.markdown(
        f'<div class="live-header">'
        f'  <div>'
        f'    <p class="card-title">Live job postings feed</p>'
        f'    <p class="card-sub">Simulated real-time stream of employer skill requests across Indian tech hubs</p>'
        f'  </div>'
        f'  <span class="live-badge"><span class="live-dot"></span>LIVE · Auto-refresh 5s</span>'
        f'</div>'
        f'<div class="live-counter">Postings received this session: {total_received}</div>',
        unsafe_allow_html=True,
    )

    feed_left, feed_right = st.columns([3, 2], gap="medium")
    with feed_left:
        feed_df = pd.DataFrame(st.session_state["live_feed_postings"])
        st.dataframe(feed_df, width="stretch", hide_index=True)

    with feed_right:
        skill_series = pd.Series(counts).sort_values(ascending=False).head(8)
        fig, ax = hbar(
            skill_series.index,
            skill_series.values,
            colors=THEME,
            size=(5.2, 3.2),
            fmt="{:.0f}",
            percent=False,
            xmax=max(skill_series.max() * 1.25, 2),
        )
        ax.set_title("Skills mentioned in live feed", fontsize=9.5, color=INK, loc="left", pad=6)
        show(fig)

    top_live_skill = skill_series.index[0]
    top_live_count = int(skill_series.iloc[0])
    takeaway(
        f"Latest posting seeks {sim_skill} for {sim_role} in {sim_city}; "
        f"{top_live_skill} leads live feed mentions so far ({top_live_count})."
    )


with tab_trend:
    with st.container(border=True):
        render_live_job_feed()

    months = sorted(trends["month"].unique())
    first2, last2 = months[:2], months[-2:]
    pivot = trends.pivot(index="skill", columns="month", values="job_postings")
    growth = ((pivot[last2].mean(axis=1) / pivot[first2].mean(axis=1) - 1) * 100).rename("growth")

    with st.container(border=True):
        card_title("Job postings per month", "Monthly job postings mentioning each selected skill (up to 6)")
        default_trends = growth.nlargest(4).index.tolist()
        chosen = st.multiselect("Skills", ALL_SKILLS, default=default_trends, max_selections=6, label_visibility="collapsed")
        if chosen:
            fig, ax = plt.subplots(figsize=(12.6, 3.8))
            month_labels = [month_name(m) for m in months]
            for i, skill_name in enumerate(chosen):
                ax.plot(
                    month_labels,
                    pivot.loc[skill_name, months].values,
                    color=LINE_COLORS[i],
                    linestyle=LINE_STYLES[i],
                    marker="o",
                    markersize=4,
                    linewidth=2.2,
                    label=skill_name,
                )
            ax.set_ylim(bottom=0)
            ax.grid(axis="x", visible=False)
            ax.tick_params(length=0)
            ax.legend(ncol=len(chosen), loc="lower left", bbox_to_anchor=(0, 1.0), frameon=False, fontsize=9)
            show(fig)
            latest_month = months[-1]
            top_skill_latest = pivot.loc[chosen, latest_month].idxmax()
            top_postings = pivot.loc[top_skill_latest, latest_month]
            takeaway(
                f"Among the selected skills, {top_skill_latest} recorded the highest demand in "
                f"{month_name(latest_month)} ({top_postings:.0f} postings)."
            )
        else:
            st.info("Select at least one skill to display monthly trends.")

    with st.container(border=True):
        card_title(
            "Fastest rising and falling skills",
            f"Posting change: {month_name(last2[0])}–{month_name(last2[1])} vs {month_name(first2[0])}–{month_name(first2[1])}",
        )
        bar_colors = [THEME if g >= 0 else THEME_LIGHT for g in growth.values]
        fig, ax = hbar(
            growth.index,
            growth.values,
            colors=bar_colors,
            size=(12.6, 6.4),
            fmt="{:+.0f}%",
            xmin=min(0, growth.min() * 1.9),
            xmax=max(growth.max() * 1.15, 1),
        )
        ax.legend(
            handles=[Patch(color=THEME, label="Rising"), Patch(color=THEME_LIGHT, label="Falling")],
            loc="lower right",
            frameon=False,
            fontsize=9,
        )
        show(fig)
        takeaway(
            f"{growth.idxmax()} grew fastest ({growth.max():+.0f}%), "
            f"while {growth.idxmin()} experienced the steepest decline ({growth.min():+.0f}%)."
        )

# ---------------------------- Data ------------------------------------------
with tab_data:
    st.info(
        "New entries are saved to the CSV files and shown instantly. "
        "On Streamlit Cloud, entries may reset when the app restarts."
    )
    st.markdown(
        "Underlying datasets linked by **student_id** (`students`, `student_skills`) and "
        "**skill** (`student_skills`, `job_skills`, `skill_trends`)."
    )
    for title, frame, name in [
        ("students.csv — student profiles", students, "students.csv"),
        ("student_skills.csv — student skill proficiencies", skills, "student_skills.csv"),
        ("job_skills.csv — role skill demand", jobs, "job_skills.csv"),
        ("skill_trends.csv — monthly job postings", trends, "skill_trends.csv"),
    ]:
        with st.expander(f"{title} ({len(frame):,} rows)"):
            st.dataframe(frame.head(100), width="stretch", hide_index=True)
            st.download_button(
                f"Download {name}",
                frame.to_csv(index=False),
                file_name=name,
                mime="text/csv",
                key=f"dl_{name}",
            )
    st.caption("Note: Dataset contains anonymized synthetic records for analytics demonstration.")
