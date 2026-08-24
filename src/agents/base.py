from abc import ABC, abstractmethod
from typing import Any, Dict
from pydantic import BaseModel

class AgentConfig(BaseModel):
    name: str
    description: str
    timeout: int = 30

class Agent(ABC):
    def __init__(self, config: AgentConfig):
        self.config = config

    @abstractmethod
    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        ...

    def __repr__(self):
        return f"<Agent:{self.config.name}>"


# ========== NOVO: Agente Remoto (n8n) ==========
class RemoteAgentConfig(AgentConfig):
    webhook_url: str
    http_method: str = "POST"
    headers: dict = {}

class RemoteAgent(Agent):
    def __init__(self, config: RemoteAgentConfig):
        super().__init__(config)
        self.webhook_url = config.webhook_url
        self.http_method = config.http_method
        self.headers = config.headers

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        import httpx
        async with httpx.AsyncClient() as client:
            resp = await client.request(
                method=self.http_method,
                url=self.webhook_url,
                json=params,
                headers=self.headers,
                timeout=self.config.timeout
            )
            resp.raise_for_status()
            return resp.json()