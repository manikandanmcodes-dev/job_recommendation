from langchain.llms import Ollama
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain

# Load LLM
llm = Ollama(model="mistral")  # Ensure 'mistral' model is available in Ollama

def generate_explanation(resume_text, recommendations):
    career_list = recommendations['Recommended_Career'].tolist()
    joined_careers = ', '.join(career_list)

    # Prompt template
    prompt_template = PromptTemplate(
        input_variables=["resume", "careers"],
        template="""
You are an expert career counselor AI.
Analyze the following resume and the career recommendations provided.

Resume Summary:
{resume}

Top Career Recommendations:
{careers}

Provide a natural, human-like explanation in simple language that explains why these careers are suitable for this person. Be encouraging, detailed, and insightful.
"""
    )

    chain = LLMChain(llm=llm, prompt=prompt_template)
    explanation = chain.run(resume=resume_text, careers=joined_careers)

    return explanation
