from typing import Any, Dict
from src.agents.base import Agent, AgentConfig
from src.agents.registry import AgentRegistry
from src.core.llm import FallbackLLM

@AgentRegistry.register("calendar_agent")
class CalendarAgent(Agent):
    def __init__(self):
        super().__init__(AgentConfig(
            name="calendar_agent",
            description="Gerencia eventos no calendÃ¡rio"
        ))

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        action = params.get("action", "list")
        if action == "create":
            return {
                "success": True,
                "message": f"Evento '{params.get('summary')}' criado (simulado)",
                "event_id": "evt_sim_123"
            }
        elif action == "list":
            return {
                "success": True,
                "events": [
                    {"summary": "ReuniÃ£o de equipe", "start": "2026-07-28T10:00:00"},
                    {"summary": "AlmoÃ§o com Ana", "start": "2026-07-29T12:00:00"}
                ]
            }
        return {"error": "AÃ§Ã£o invÃ¡lida"}
