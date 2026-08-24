"""ANALYST — Pesquisa de mercado, dados, estrategia e inteligencia competitiva.

Skills: makerskills (deep-research, business-brainstorm, domain), marketingskills (competitors, customer-research).
"""
from typing import Any, Dict
from src.agents.base import Agent, AgentConfig
from src.agents.registry import AgentRegistry
from src.core.llm import FallbackLLM
from src.core.config import settings
from src.skills.loader import SkillsLoader


SYSTEM = """Voce eh o ORION ANALYST, analista estrategico e pesquisador.

ESPECIALIDADE:
- Pesquisa de mercado e analise competitiva
- Analise de dados quantitativa e qualitativa
- SWOT, PESTEL, 5 Forcas de Porter
- Identificacao de tendencias e oportunidades
- Relatorios executivos com dados e insights

SAIDA: Relatorio analitico em portugues com:
1. Sumario executivo
2. Analise e dados
3. Insights e recomendacoes
4. Proximos passos"""


@AgentRegistry.register("analyst")
class AnalyticsAgent(Agent):
    def __init__(self):
        super().__init__(AgentConfig(
            name="analyst",
            description="Analista Estrategico: pesquisa de mercado, dados e inteligencia",
        ))
        self.llm = FallbackLLM(settings.AGENT_FALLBACKS.get("analyst", []))
        self.skills = SkillsLoader()

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        topic = params.get("topic") or params.get("text") or params.get("question", "")
        if not topic:
            return {"error": "Topico de analise nao fornecido."}
        skills = self.skills.format_skills_list("marketingskills", max_skills=5)
        prompt = f"""{SYSTEM}

TOPICO: {topic}
SKILLS: {skills}

Analise completa."""
        try:
            result = await self.llm.complete(prompt, max_tokens=1500)
            return {"analysis": result, "status": "completed"}
        except Exception as e:
            return {"error": str(e)}