import streamlit as st
from roadmap_llm import chain
from pdf_ext import generate_career_pdf
from naukri import fetch_job_details

def app():
    st.title("🗺 30-Day Learning Roadmap & PDF")

    if 'gap' not in st.session_state or not st.session_state['gap']:
        st.warning("Please analyze your skill gap first on the Skill Analyzer page!")
        return

    gap = st.session_state['gap']
    selected_career = st.session_state.get('selected_career', None)
    selected_company = st.session_state.get('selected_company', None)
    resume_text = st.session_state.get('resume_text', "")

    if st.button("📅 Generate 30-Day Roadmap"):
        with st.spinner("Creating personalized roadmap..."):
            inputs = {
                "target_role": selected_career,
                "target_company": selected_company,
                "missing_skills": ", ".join(gap),
                "day": 30
            }
            roadmap = chain.invoke(inputs)
            st.session_state['roadmap'] = roadmap
            st.code(roadmap, language="markdown")

    roadmap = st.session_state.get('roadmap', None)
    explanation = st.session_state.get('explanation', "No explanation available.")

    if roadmap and st.button("📥 Download Career PDF Report"):
        job_details = fetch_job_details(selected_career, selected_company) or {}
        pdf_data = {
            "Job Title": selected_career,
            "Company": selected_company,
            "Experience": job_details.get("Experience", "N/A"),
            "Location": job_details.get("Location", "N/A"),
            "Link": job_details.get("Link", "N/A"),
            "user_skills_set": st.session_state.get('user_skills', []),
            "missing_skills": gap,
            "explanation": explanation,
            "Roadmap": roadmap
        }
        pdf_file = generate_career_pdf(pdf_data)

        with open(pdf_file, "rb") as f:
            st.download_button(
                label="Click to download your career PDF",
                data=f,
                file_name=pdf_file,
                mime="application/pdf"
            )
