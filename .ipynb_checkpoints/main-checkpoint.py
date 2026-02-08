import streamlit as st
from PyPDF2 import PdfReader
import pandas as pd
import re

# Import your modules
from recommender import recommend_career
from explainer import generate_explanation
from skill_gap import load_dataset, get_company_skills, analyze_skill_gap
from naukri import fetch_skills_from_naukri, fetch_job_details
from roadmap_llm import chain as roadmap_chain
from pdf_ext import generate_career_pdf

st.set_page_config(page_title="AI Career Recommender", layout="wide")
st.sidebar.title("Navigation")

# Sidebar for section selection
page = st.sidebar.radio("Go to", ["Home", "Skill Analyzer", "30-Day Roadmap & PDF", "Career Chatbot"])

# ---------------------------- Home -----------------------------
if page == "Home":
    st.title("📄 AI Career Recommender")
    st.write("Welcome! Upload your resume to get started.")
    
    uploaded_file = st.file_uploader("Upload your Resume (PDF)", type="pdf")
    
    if uploaded_file:
        pdf = PdfReader(uploaded_file)
        resume_text = "".join([page.extract_text() or "" for page in pdf.pages])
        st.success("Resume uploaded successfully!")
        st.text_area("Resume Text", resume_text, height=200)

# ---------------------------- Skill Analyzer -----------------------------
elif page == "Skill Analyzer":
    st.title("🏢 Skill Analyzer")
    
    uploaded_file = st.file_uploader("Upload your Resume (PDF)", type="pdf", key="skill_analyzer")
    if uploaded_file:
        pdf = PdfReader(uploaded_file)
        resume_text = "".join([page.extract_text() or "" for page in pdf.pages])
        
        dataset = load_dataset()
        # Example: select career & company
        careers = sorted({record["Job Title"] for record in dataset})
        selected_career = st.selectbox("Select Career", careers)
        companies = sorted({record["Company"] for record in dataset if record["Job Title"] == selected_career})
        selected_company = st.selectbox("Select Company", companies)
        
        # Extract skills
        predefined_skills = ["Python", "Java", "SQL", "React", "Machine Learning"]
        user_skills = [skill for skill in predefined_skills if re.search(rf"\b{re.escape(skill)}\b", resume_text, re.IGNORECASE)]
        
        required_skills = get_company_skills(dataset, selected_career, selected_company)
        missing_skills = analyze_skill_gap(user_skills, required_skills)
        
        st.write("Your Skills:", user_skills)
        st.write("Required Skills:", required_skills)
        st.write("Missing Skills:", missing_skills)

# ---------------------------- Roadmap -----------------------------
elif page == "30-Day Roadmap & PDF":
    st.title("📅 30-Day Personalized Roadmap")
    
    # Example inputs
    target_role = st.text_input("Target Role")
    target_company = st.text_input("Target Company")
    missing_skills_input = st.text_input("Missing Skills (comma-separated)")
    
    if st.button("Generate Roadmap"):
        missing_skills = [s.strip() for s in missing_skills_input.split(",") if s.strip()]
        inputs = {
            "target_role": target_role,
            "target_company": target_company,
            "missing_skills": ", ".join(missing_skills),
            "day": 30
        }
        roadmap = roadmap_chain.invoke(inputs)
        st.code(roadmap, language="markdown")
        
        # Optionally generate PDF
        if st.button("Generate PDF"):
            pdf_data = {
                "Job Title": target_role,
                "Company": target_company,
                "user_skills_set": [],
                "missing_skills": missing_skills,
                "explanation": "Example explanation",
                "Roadmap": roadmap
            }
            pdf_file = generate_career_pdf(pdf_data)
            with open(pdf_file, "rb") as f:
                st.download_button("Download PDF", f, file_name=pdf_file, mime="application/pdf")

# ---------------------------- Career Chatbot -----------------------------
elif page == "Career Chatbot":
    st.title("💬 AI Career Chatbot")
    
    user_question = st.text_input("Ask a career-related question:")
    if st.button("Ask"):
        st.write("Answer from AI: (example response)")
        # Here you can call your Mistral LLM chatbot function
