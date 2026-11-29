# Student Skill-Gap Dashboard

A Streamlit dashboard that shows what skills CHRIST University students have, what skills employers ask for, and where the gaps are. It is a descriptive dashboard (it summarises and compares data; there is no prediction).

All data is synthetic. It is made up by `generate_skill_data.py`.

## Files

| File | What it does |
|---|---|
| `generate_skill_data.py` | Creates the 4 dummy CSV files |
| `app.py` | The dashboard |
| `requirements.txt` | Libraries to install |
| `.streamlit/config.toml` | Colours and theme |
| `assets/christ_logo.png` | CHRIST University logo (shown in the header, sidebar and browser tab) |

## How to run

1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. Install the libraries: `pip install -r requirements.txt`
4. Create the dummy data: `python generate_skill_data.py`
5. Start the dashboard: `streamlit run app.py`

The dashboard opens in your browser at http://localhost:8501.

## Dataset (4 linked CSV files)

- `students.csv`: student_id, department, batch_year, semester, cgpa, target_role
- `student_skills.csv`: student_id, skill, skill_category, proficiency_level, skill_source, last_updated
- `job_skills.csv`: role, skill, skill_category, demand_pct, importance
- `skill_trends.csv`: month, skill, job_postings

`students` and `student_skills` are linked by `student_id`. `student_skills`, `job_skills` and `skill_trends` are linked by `skill`.

## Deploy

Push the whole folder (including the 4 CSV files) to GitHub, then create an app on Streamlit Community Cloud and select `app.py`.
