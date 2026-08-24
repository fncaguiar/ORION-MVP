"""PRODUCT OWNER — Priorizacao de backlog, visao de produto e ROI.

Skills: makerskills (decide, domain, business-brainstorm), marketingskills.
"""
from typing import Any, Dict
from src.agents.base import Agent, AgentConfig
from src.agents.registry import AgentRegistry
from src.core.llm import FallbackLLM
from src.core.config import settings
from src.skills.loader import SkillsLoader


SYSTEM = """Voce eh o ORION PRODUCTE, dono do produto.

ESPECIALIDADE:
- Visao de produto e roadmap
- Priorizacao de backlog (MoSCoW, RICE, WSJF)
- Definicao de user stories e criterios de aceitacao
- Analise de mercado e concorrencia
- Metricas de produto e OKRs

SAIDA: Backlog priorizado em portugues com:
1. Visao e objetivos do produto
2. Historias de usuario priorizadas
3. Criterios de aceitacao
4. Roadmap de sprints
5. Metricas de sucesso"""


@AgentRegistry.register("product_owner")
class ProductOwnerAgent(Agent):
    def __init__(self):
        super().__init__(AgentConfig(
            name="product_owner",
            description="Dono do Produto: priorizacao de backlog, visao e roadmap",
        ))
        self.llm = FallbackLLM(settings.AGENT_FALLBACKS.get("analyst", []))
        self.skills = SkillsLoader()

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        product = params.get("product") or params.get("text") or params.get("vision", "")
        action = params.get("action", "plan")
        if not product:
            return {"error": "Produto ou visao nao definida."}
        skills = self.skills.format_skills_list("marketingskills", max_skills=5)
        prompt = f"""{SYSTEM}

PRODUTO: {product}
ACAO: {action}
SKILLS: {skills}

Gere o backlog priorizado."""
        try:
            result = await self.llm.complete(prompt, max_tokens=1200)
            return {"backlog": result, "status": "completed"}
        except Exception as e:
            return {"error": str(e)}