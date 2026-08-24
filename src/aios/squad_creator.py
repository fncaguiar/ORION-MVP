"""Squad Creator: monta equipes de agentes especialistas."""
import json
import random
from pathlib import Path
from src.core.llm import FallbackLLM
from src.core.config import settings


class SquadCreator:
    def __init__(self, roster_path: str = None):
        if roster_path is None:
            roster_path = Path(__file__).parent / "agent_roster.json"
        with open(roster_path, "r", encoding="utf-8") as f:
            self.roster = json.load(f)

    def form_squad(self, required_skills: list[str], max_members: int = 5) -> list[dict]:
        """Seleciona os agentes mais adequados com base nas habilidades requeridas."""
        scored = []
        for agent in self.roster:
            agent_skills = set(agent["skills"])
            required = set(required_skills)
            match_count = len(agent_skills & required)
            if match_count > 0:
                scored.append((match_count, agent))
        scored.sort(key=lambda x: -x[0])
        squad = [agent for _, agent in scored[:max_members]]
        return squad

    async def create_specialized_squad(self, project_description: str, context: str = "") -> dict:
        """Usa o LLM para identificar as skills necessárias e montar uma squad."""
        llm = FallbackLLM(settings.AGENT_FALLBACKS["analyst"])
        prompt = f"""Analise a descrição do projeto e liste as habilidades necessárias (em inglês, separadas por vírgula).
Descrição: {project_description}
Responda apenas com a lista de habilidades, sem texto adicional."""
        try:
            response = await llm.complete(prompt, max_tokens=100)
            required_skills = [s.strip() for s in response.split(",") if s.strip()]
        except Exception:
            # Fallback local: mapeamento expandido de palavras-chave
            desc_lower = project_description.lower()
            skills_map = {
                "marketing": ["marketing", "campaigns", "social_media", "email_marketing"],
                "sistema": ["system_design", "api_design"],
                "automação": ["python", "backend", "ci_cd"],
                "site": ["frontend", "ui_ux", "javascript"],
                "banco": ["sql", "data_modeling"],
                "deploy": ["ci_cd", "docker", "cloud"],
                "teste": ["testing", "automation"],
            }
            required_skills = []
            for key, skills in skills_map.items():
                if key in desc_lower:
                    required_skills.extend(skills)
            if not required_skills:
                required_skills = ["python", "research"]  # genérico

        squad = self.form_squad(required_skills)
        return {
            "required_skills": required_skills,
            "members": [agent["id"] for agent in squad],
            "squad": squad,
        }