from typing import Any, Dict
from src.agents.base import Agent, AgentConfig
from src.agents.registry import AgentRegistry
from src.core.config import settings
from src.core.llm import FallbackLLM
import httpx

@AgentRegistry.register("web_searcher")
class WebSearcher(Agent):
    def __init__(self):
        super().__init__(AgentConfig(
            name="web_searcher",
            description="Busca informações na internet"
        ))
        self.tavily_key = settings.TAVILY_API_KEY
        # Usa o fallback "developer" (ou um específico para busca)
        self.agent_llm = FallbackLLM(settings.AGENT_FALLBACKS.get("developer", []))

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        query = params.get("query", "")
        if not query:
            return {"error": "Query vazia"}

        if self.tavily_key:
            try:
                async with httpx.AsyncClient() as client:
                    resp = await client.post(
                        "https://api.tavily.com/search",
                        json={"api_key": self.tavily_key, "query": query, "max_results": 3}
                    )
                    data = resp.json()
                    results = data.get("results", [])
            except Exception as e:
                return {"error": str(e)}
        else:
            results = [{"title": "Simulação", "content": f"Dados sobre {query}"}]

        try:
            summary = await self.agent_llm.complete(f"Resuma em português: {results}")
            return {"success": True, "results": results, "summary": summary}
        except Exception as e:
            return {"success": True, "results": results, "error_llm": str(e)}