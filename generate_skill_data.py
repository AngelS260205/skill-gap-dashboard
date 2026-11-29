"""
STEP 1 - Create the dummy (synthetic) dataset for the Skill-Gap Dashboard.

All data is made up by this script. No real student information is used.

Run it with:   python generate_skill_data.py

It creates 4 CSV files in the same folder as this script:
    students.csv        -> one row per student
    student_skills.csv  -> one row per student per skill
    job_skills.csv      -> one row per job role per skill (employer demand)
    skill_trends.csv    -> job postings per skill for each month
"""
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(__file__).parent          # save the CSV files next to this script
rng = np.random.default_rng(7)       # fixed seed, so you get the same data every time

# ----------------------------------------------------------------------------
# 1. The skills we track, and the category of each skill
# ----------------------------------------------------------------------------
SKILLS = {
    "Python": "Programming", "Java": "Programming",
    "SQL": "Data & Analytics", "Excel": "Data & Analytics", "Power BI": "Data & Analytics",
    "Statistics": "Data & Analytics", "Machine Learning": "Data & Analytics",
    "Git": "Tools & Cloud", "Docker": "Tools & Cloud",
    "Cloud (AWS/Azure)": "Tools & Cloud", "REST APIs": "Tools & Cloud",
    "Financial Modelling": "Domain", "AutoCAD": "Domain", "MATLAB": "Domain", "Embedded C": "Domain",
    "Communication": "Soft Skills", "Problem Solving": "Soft Skills", "Teamwork": "Soft Skills",
}

# ----------------------------------------------------------------------------
# 2. Employer demand: for each job role, % of job postings that ask for a skill
# ----------------------------------------------------------------------------
ROLES = {
    "Software Developer": {"Python": 78, "Java": 72, "SQL": 70, "Git": 85, "REST APIs": 66, "Docker": 52,
                           "Cloud (AWS/Azure)": 48, "Problem Solving": 88, "Communication": 64},
    "Data Analyst": {"SQL": 92, "Excel": 86, "Power BI": 78, "Python": 74, "Statistics": 68,
                     "Communication": 72, "Problem Solving": 66},
    "Data Scientist": {"Python": 94, "Machine Learning": 88, "SQL": 80, "Statistics": 82,
                       "Cloud (AWS/Azure)": 52, "Git": 58, "Docker": 40, "Communication": 60,
                       "Problem Solving": 70},
    "Business Analyst": {"Excel": 90, "SQL": 70, "Power BI": 64, "Communication": 88, "Problem Solving": 76,
                         "Financial Modelling": 52, "Statistics": 44},
    "Core Engineer": {"AutoCAD": 72, "MATLAB": 66, "Embedded C": 60, "Excel": 50, "Problem Solving": 82,
                      "Communication": 58},
}

# ----------------------------------------------------------------------------
# 3. Departments: students per batch, chance that a student knows each skill,
#    and which job roles the students of that department aim for
# ----------------------------------------------------------------------------
DEPTS = {
    "Computer Science": (
        110,
        {"Python": .9, "Java": .8, "SQL": .75, "Git": .8, "REST APIs": .6, "Docker": .35,
         "Cloud (AWS/Azure)": .3, "Machine Learning": .3, "Problem Solving": .8,
         "Communication": .5, "Excel": .35, "Statistics": .3, "Teamwork": .6},
        {"Software Developer": .7, "Data Scientist": .3}),
    "Data Science": (
        90,
        {"Python": .95, "SQL": .85, "Statistics": .8, "Machine Learning": .75, "Excel": .6,
         "Power BI": .45, "Cloud (AWS/Azure)": .4, "Git": .55, "Docker": .25,
         "Communication": .5, "Problem Solving": .75, "Teamwork": .55},
        {"Data Scientist": .6, "Data Analyst": .4}),
    "Electronics": (
        70,
        {"MATLAB": .7, "Embedded C": .75, "Python": .5, "AutoCAD": .35, "Excel": .5,
         "Problem Solving": .75, "Communication": .45, "Teamwork": .55},
        {"Core Engineer": .8, "Software Developer": .2}),
    "Mechanical": (
        60,
        {"AutoCAD": .8, "MATLAB": .6, "Excel": .55, "Problem Solving": .72, "Communication": .45,
         "Python": .25, "Teamwork": .6},
        {"Core Engineer": 1.0}),
    "Business Admin": (
        100,
        {"Excel": .85, "Power BI": .5, "SQL": .4, "Communication": .8, "Financial Modelling": .5,
         "Problem Solving": .65, "Statistics": .35, "Teamwork": .7},
        {"Business Analyst": .7, "Data Analyst": .3}),
    "Commerce": (
        90,
        {"Excel": .8, "Financial Modelling": .6, "Communication": .7, "Power BI": .3, "SQL": .25,
         "Statistics": .3, "Problem Solving": .6, "Teamwork": .6},
        {"Business Analyst": .8, "Data Analyst": .2}),
}

BATCHES = [2023, 2024, 2025, 2026]
SOURCES = ["Course", "Certification", "Project", "Internship", "Self-learning"]

# ----------------------------------------------------------------------------
# 4. Create students and their skills
# ----------------------------------------------------------------------------
students, student_skills = [], []
next_id = 1

for year in BATCHES:
    for dept, (count, skill_prob, roles) in DEPTS.items():
        # a little random variation in batch size
        for _ in range(int(count * rng.uniform(0.92, 1.08))):
            student_id = f"S{next_id:05d}"
            next_id += 1

            cgpa = float(np.clip(rng.normal(7.4, 0.9), 5.0, 10.0))
            target = rng.choice(list(roles), p=list(roles.values()))

            students.append({
                "student_id": student_id,
                "department": dept,
                "batch_year": year,
                "semester": int(rng.choice([5, 6, 7, 8])),
                "cgpa": round(cgpa, 2),
                "target_role": target,
            })

            for skill, category in SKILLS.items():
                # chance of knowing the skill (a bit higher for newer batches)
                chance = skill_prob.get(skill, 0.08) + (year - 2023) * 0.03
                if rng.random() < min(chance, 0.97):
                    # proficiency 1-5, a bit higher for high CGPA and newer batches
                    mean_level = 2.7 + (cgpa - 7.4) * 0.35 + (year - 2023) * 0.15
                    level = int(np.clip(round(rng.normal(mean_level, 1.0)), 1, 5))
                    student_skills.append({
                        "student_id": student_id,
                        "skill": skill,
                        "skill_category": category,
                        "proficiency_level": level,
                        # most skills come from courses, fewer from internships
                        "skill_source": rng.choice(SOURCES, p=[0.35, 0.20, 0.20, 0.10, 0.15]),
                        "last_updated": f"2026-{rng.integers(1, 12):02d}-{rng.integers(1, 28):02d}",
                    })

pd.DataFrame(students).to_csv(OUT / "students.csv", index=False)
pd.DataFrame(student_skills).to_csv(OUT / "student_skills.csv", index=False)

# ----------------------------------------------------------------------------
# 5. Employer demand table
# ----------------------------------------------------------------------------
job_rows = []
for role, skill_demand in ROLES.items():
    for skill, demand in skill_demand.items():
        job_rows.append({
            "role": role,
            "skill": skill,
            "skill_category": SKILLS[skill],
            "demand_pct": demand,
            "importance": "High" if demand >= 75 else "Medium" if demand >= 55 else "Low",
        })
pd.DataFrame(job_rows).to_csv(OUT / "job_skills.csv", index=False)

# ----------------------------------------------------------------------------
# 6. Monthly trend of job postings per skill (some skills rise faster)
# ----------------------------------------------------------------------------
growth = {"Machine Learning": 9, "Python": 7, "Docker": 6, "Cloud (AWS/Azure)": 6,
          "Power BI": 4, "SQL": 3, "Java": -1, "Excel": 0}   # other skills grow by 1
months = pd.period_range("2025-12", "2026-11", freq="M")
trend_rows = []
for skill in SKILLS:
    start = rng.integers(220, 520)
    for i, month in enumerate(months):
        postings = start + growth.get(skill, 1) * i * 4 + rng.normal(0, 14)
        trend_rows.append({"month": str(month), "skill": skill, "job_postings": int(max(postings, 20))})
pd.DataFrame(trend_rows).to_csv(OUT / "skill_trends.csv", index=False)

print("Done. Files created in:", OUT)
print(f"  students.csv        : {len(students)} rows")
print(f"  student_skills.csv  : {len(student_skills)} rows")
print(f"  job_skills.csv      : {len(job_rows)} rows")
print(f"  skill_trends.csv    : {len(trend_rows)} rows")
