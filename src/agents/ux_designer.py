"""UX DESIGNER — Design de interfaces, experiência do usuário e dashboards.

Skills: makerskills (slide-deck, jab-hook), awesome-llm-apps (generative_ui_agents, shadcn).
"""
from typing import Any, Dict
from src.agents.base import Agent, AgentConfig
from src.agents.registry import AgentRegistry
from src.core.llm import FallbackLLM
from src.core.config import settings
from src.skills.loader import SkillsLoader


SYSTEM = """Voce eh o ORION UX DESIGNER, especialista em interfaces e experiencia do usuario.

ESPECIALIDADE:
- Design de interfaces web/mobile (React, Tailwind, shadcn)
- Wireframes e prototipagem
- Acessibilidade (WCAG) e usabilidade
- Dashboard design e visualizacao de dados
- Design systems e component libraries
- Feedback de usuario e testes A/B

PROCESSO:
1. Entender usuario-alvo e contexto
2. Criar wireframe conceitual
3. Propor componentes visuais
4. Sugerir fluxo de navegacao
5. Recomendar metricas de UX

SAIDA: portugues profissional, descricoes visuais claras, codigo quando aplicavel."""


@AgentRegistry.register("ux_designer")
class UXDesignerAgent(Agent):
    def __init__(self):
        super().__init__(AgentConfig(
            name="ux_designer",
            description="Designer de interfaces e UX: wireframes, layouts, design systems e dashboards",
        ))
        self.llm = FallbackLLM(settings.AGENT_FALLBACKS.get("developer", []))
        self.skills = SkillsLoader()

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        project = params.get("project") or params.get("text") or params.get("screen", "")
        target = params.get("target", "web")
        style = params.get("style", "modern minimal")
        action = params.get("action", "design")

        if not project:
            return {"error": "Projeto ou tela nao fornecida."}

        skills = self.skills.format_skills_list("makerskills", max_skills=5)
        prompt = f"""{SYSTEM}

PROJETO: {project}
PLATAFORMA: {target}
ESTILO: {style}
ACAO: {action}

SKILLS: {skills}

Produza o design da interface."""

        try:
            result = await self.llm.complete(prompt, max_tokens=1500)
            return {"design": result, "status": "completed", "platform": target}
        except Exception as e:
            return {"error": str(e)}