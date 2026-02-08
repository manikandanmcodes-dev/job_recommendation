import pandas as pd

def fetch_skills_from_naukri(career, company):
    try:
        df = pd.read_csv("all_cs_jobs_with_skills.csv")  # Make sure file name matches
    except FileNotFoundError:
        return []

    # Lowercase for better matching
    company = company.lower()
    career = career.lower()

    # Filter rows based on both job title and company
    filtered = df[
        df['Company'].str.lower().str.contains(company, na=False) &
        df['Job Title'].str.lower().str.contains(career, na=False)
    ]

    if filtered.empty:
        return []

    # Extract and clean skills
    skill_set = set()
    for skills in filtered['Skills'].dropna():
        for skill in skills.split(','):
            skill_set.add(skill.strip())

    return sorted(skill_set)

def fetch_job_details(career, company):
    try:
        df = pd.read_csv("all_cs_jobs_with_skills.csv")
    except FileNotFoundError:
        return None

    career = career.lower()
    company = company.lower()

    filtered = df[
        df['Company'].str.lower().str.contains(company, na=False) &
        df['Job Title'].str.lower().str.contains(career, na=False)
    ]

    if filtered.empty:
        return None

    record = filtered.iloc[0]

    details = {
        "Experience": record.get("Experience", "N/A"),
        "Location": record.get("Location", "N/A"),
        "Link": record.get("Link", "N/A")
    }
    return details
