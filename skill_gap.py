import json
import pandas as pd

# 1. Convert CSV to JSON (pretty-printed, array format)
df = pd.read_csv("all_cs_jobs_with_skills.csv")
df.to_json("all_cs_jobs_with_skills.json", orient="records", indent=4)

# 2. Load the saved JSON dataset
def load_dataset(filepath="all_cs_jobs_with_skills.json"):
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)

# 3. Get skills for a given career and company
def get_company_skills(data, career, company):
    for record in data:
        if record.get("Job Title") == career and record.get("Company") == company:
            return record.get("Skills", "").split(", ")
    return []

# 4. Analyze skill gap (case-insensitive)
def analyze_skill_gap(user_skills, required_skills):
    user_skills_set = set(skill.strip().lower() for skill in user_skills)
    required_skills_set = set(skill.strip().lower() for skill in required_skills)
    missing_skills = list(required_skills_set - user_skills_set)
    return missing_skills
