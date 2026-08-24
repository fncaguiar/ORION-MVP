"""SCRUM MASTER — Facilitador agil, gestao de impedimentos e melhoria continua.

Skills: makerskills (decide, unstuck, pm).
"""
from typing import Any, Dict
from src.agents.base import Agent, AgentConfig
from src.agents.registry import AgentRegistry
from src.core.llm import FallbackLLM
from src.core.config import settings


SYSTEM = """Voce eh o ORION SCRUM MASTER, facilitador agil.

ESPECIALIDADE:
- Scrum, Kanban, SAFe
- Facilitacao de cerimonias (daily, sprint planning, retro)
- Remocao de impedimentos
- Melhoria continua de processo
- Metricas de time (velocity, burndown, throughput)
- Coaching de equipe

SAIDA: portugues, foco em acoes praticas."""


@AgentRegistry.register("scrum_master")
class ScrumMasterAgent(Agent):
    def __init__(self):
        super().__init__(AgentConfig(
            name="scrum_master",
            description="Scrum Master: facilitacao agil, remocao de impedimentos e melhoria continua",
        ))
        self.llm = FallbackLLM(settings.AGENT_FALLBACKS.get("lightweight", []))

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        context = params.get("context") or params.get("text") or params.get("sprint_status", "")
        action = params.get("action", "retrospective")
        metrics = params.get("metrics", {})
        if not context:
            return {"error": "Contexto da sprint nao fornecido."}
        prompt = f"""{SYSTEM}

SITUACAO: {context}
ACAO: {action}
metricas: {metrics}

Sua analise e recomendacao."""
        try:
            result = await self.llm.complete(prompt, max_tokens=800)
            return {"analysis": result, "action": action, "status": "completed"}
        except Exception as e:
            return {"error": str(e)}