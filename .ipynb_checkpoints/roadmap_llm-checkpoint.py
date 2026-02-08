# roadmap_llm.py
import json
from typing import List, Union, Optional, Dict, Any

from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain

# Import Ollama LLM
try:
    from langchain_ollama import OllamaLLM
    DEFAULT_LLM_CLASS = OllamaLLM
except Exception:
    try:
        from langchain.llms import Ollama
        DEFAULT_LLM_CLASS = Ollama
    except Exception:
        DEFAULT_LLM_CLASS = None

# Import skill gap functions
from skill_gap import analyze_skill_gap, load_dataset, get_company_skills

ROADMAP_PROMPT_TEMPLATE = """
You are an expert career mentor AI that creates actionable learning roadmaps.
User goal: become a "{target_role}" at "{target_company}".
Days available: {days}.
Missing skills: {missing_skills}

Requirements:
- Produce step-by-step learning plan for each missing skill
- Break plan into weeks & monthly milestones
- Include daily tasks, online resources, mini-projects
- Suggest a final capstone project integrating all skills
- Add interview readiness tips
- Output JSON with fields: "markdown" and "plan"
"""

def _normalize_missing_skills(missing_skills: Union[List[str], str]) -> List[str]:
    if not missing_skills:
        return []
    if isinstance(missing_skills, str):
        skills = [s.strip() for s in missing_skills.replace("\n", ",").split(",") if s.strip()]
    else:
        skills = [s.strip() for s in missing_skills if isinstance(s, str) and s.strip()]
    seen = set()
    out = []
    for s in skills:
        key = s.lower()
        if key not in seen:
            seen.add(key)
            out.append(s)
    return out

def build_prompt(target_role: str, target_company: str, missing_skills: List[str], days: int) -> str:
    skills_str = ", ".join(missing_skills) if missing_skills else "None"
    return ROADMAP_PROMPT_TEMPLATE.format(
        target_role=target_role,
        target_company=target_company,
        missing_skills=skills_str,
        days=days
    )

class RoadmapGenerator:
    def __init__(
        self,
        model: str = "gemma:2b",
        llm_class: Optional[Any] = DEFAULT_LLM_CLASS,
        temperature: float = 0.2,
        max_tokens: int = 1500,
        **llm_kwargs
    ):
        if llm_class is None:
            raise RuntimeError("No Ollama LLM class available.")
        self.llm = llm_class(model=model, temperature=temperature, max_tokens=max_tokens, **llm_kwargs)
        self.prompt = PromptTemplate(template=ROADMAP_PROMPT_TEMPLATE, input_variables=[
            "target_role", "target_company", "missing_skills", "days"
        ])
        self.chain = LLMChain(llm=self.llm, prompt=self.prompt)
        self.dataset = load_dataset()

    def compute_missing_skills(self, user_skills: List[str], target_role: str, target_company: str) -> List[str]:
        required_skills = get_company_skills(self.dataset, target_role, target_company)
        return analyze_skill_gap(user_skills, required_skills)

    def generate_roadmap(self, user_skills: List[str], target_role: str, target_company: str, days: int = 30) -> Dict[str, Any]:
        missing_skills = self.compute_missing_skills(user_skills, target_role, target_company)
        if not missing_skills:
            return {"markdown": "✅ You already have all required skills!", "plan": {}, "raw": None}

        normalized = _normalize_missing_skills(missing_skills)
        raw_output = self.chain.run(
            target_role=target_role,
            target_company=target_company,
            missing_skills=", ".join(normalized),
            days=days
        )

        result = {"raw": raw_output, "markdown": None, "plan": None}
        try:
            parsed = json.loads(raw_output)
            if isinstance(parsed, dict):
                result["markdown"] = parsed.get("markdown") or raw_output
                result["plan"] = parsed.get("plan")
            else:
                result["markdown"] = raw_output
        except Exception:
            result["markdown"] = raw_output

        return result

# -----------------------
# Expose a default chain for direct import
# -----------------------
default_generator = RoadmapGenerator(model="gemma:2b")
chain = default_generator.chain  # Now you can do: from roadmap_llm import chain
