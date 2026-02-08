from fpdf import FPDF
from recommender import recommend_career
from explainer import generate_explanation
from naukri import fetch_skills_from_naukri
from skill_gap import analyze_skill_gap
from roadmap_llm import chain as roadmap_chain  # import your LLM chain
from langchain.prompts import PromptTemplate

def generate_career_pdf(data, filename="career_recommendation.pdf"):
    pdf = FPDF()
    pdf.add_page()
    
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, f"Career Recommendation for {data['Job Title']}", ln=True)
    
    pdf.set_font("Arial", size=12)
    pdf.ln(5)
    pdf.cell(0, 10, f"Company: {data['Company']}", ln=True)
    pdf.cell(0, 10, f"Experience Required: {data['Experience']}", ln=True)
    pdf.cell(0, 10, f"Location: {data['Location']}", ln=True)
    pdf.ln(5)
    
    pdf.cell(0, 10, "Your Current Skills:", ln=True)
    pdf.multi_cell(0, 10, ", ".join(data['user_skills_set']))
    
    pdf.cell(0, 10, "Missing Skills:", ln=True)
    pdf.multi_cell(0, 10, ", ".join(data['missing_skills']))
    pdf.ln(5)
    
    pdf.cell(0, 10, "Career Explanation:", ln=True)
    pdf.multi_cell(0, 10, data['explanation'])
    pdf.ln(5)
    
    pdf.cell(0, 10, "Roadmap:", ln=True)
    # If roadmap is a dict:
    if isinstance(data['Roadmap'], dict):
        for day, task in data['Roadmap'].items():
            pdf.cell(0, 10, f"{day}: {task}", ln=True)
    else:
        # If roadmap is string (from LLM)
        pdf.multi_cell(0, 10, data['Roadmap'])
    pdf.ln(5)
    
    pdf.cell(0, 10, f"Job Link: {data['Link']}", ln=True)
    
    pdf.output(filename)
    print(f"PDF saved as {filename}")
    return filename 
