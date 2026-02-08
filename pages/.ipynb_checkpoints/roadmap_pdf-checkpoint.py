import streamlit as st
from roadmap_llm import chain
from pdf_ext import generate_career_pdf
from skill_gap import load_dataset, get_company_skills, analyze_skill_gap

st.title("📅 30-Day Roadmap & PDF")

# Input for career & company
career = st.text_input("Enter target career:")
company = st.text_input("Enter target company:")
missing_skills = st.text_area("Enter missing skills (comma-separated):")

if st.button("Generate Roadmap"):
    inputs = {
        "target_role": career,
        "target_company": company,
        "missing_skills": missing_skills,
        "day": 30
    }
    roadmap = chain.invoke(inputs)
    st.markdown("### 🗺 Personalized 30-Day Learning Roadmap")
    st.code(roadmap, language="markdown")

    if st.button("📥 Download PDF"):
        pdf_data = {
            "Job Title": career,
            "Company": company,
            "user_skills_set": [],
            "missing_skills": missing_skills.split(","),
            "explanation": "",
            "Roadmap": roadmap
        }
        pdf_file = generate_career_pdf(pdf_data)
        with open(pdf_file, "rb") as f:
            st.download_button("Download PDF", f, file_name=pdf_file, mime="application/pdf")
