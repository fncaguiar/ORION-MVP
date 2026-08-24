"""PROJECT MANAGER — Planejamento, cronograma, riscos e coordenacao.

Skills: makerskills (pm, decide, business-brainstorm, unstuck).
"""
import re, json
from typing import Any, Dict, List
from src.agents.base import Agent, AgentConfig
from src.agents.registry import AgentRegistry
from src.core.llm import FallbackLLM
from src.core.config import settings
from src.skills.loader import SkillsLoader


SYSTEM = """Voce eh o ORION PROJECT MANAGER, gestor de projetos.

ESPECIALIDADE:
- Planejamento de projetos (PMBOK, Agile, Kanban)
- Cronograma e milestones com caminho critico
- Gestao de riscos e matriz RACI
- Definicao de recursos e orcamento
- Comunicacao e status reports

SAIDA: Plano de projeto em portugues com:
1. Escopo e objetivos
2. Cronograma com milestones
3. Riscos e dependencias
4. Alocacao de agentes
5. Criterios de sucesso"""


@AgentRegistry.register("project_manager")
class ProjectManagerAgent(Agent):
    def __init__(self):
        super().__init__(AgentConfig(
            name="project_manager",
            description="Gerente de Projetos: planejamento, cronograma, riscos e coordenacao de squads",
        ))
        self.llm = FallbackLLM(settings.AGENT_FALLBACKS.get("aios_master", []))
        self.skills = SkillsLoader()

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        project = params.get("project") or params.get("text") or params.get("goal", "")
        deadline = params.get("deadline", "indefinido")
        team = params.get("team", ["architect", "developer", "qa_tester"])

        if not project:
            return {"error": "Projeto nao definido."}

        skills = self.skills.format_skills_list("makerskills", max_skills=5)
        prompt = f"""{SYSTEM}

PROJETO: {project}
DEADLINE: {deadline}
EQUIPE: {', '.join(team)}
SKILLS: {skills}

Crie o plano de projeto completo."""

        try:
            plan = await self.llm.complete(prompt, max_tokens=1500)
            return {"plan": plan, "team": team, "status": "completed"}
        except Exception as e:
            return {"error": str(e)}