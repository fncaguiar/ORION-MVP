from typing import Dict, Type
from src.agents.base import Agent, RemoteAgent, RemoteAgentConfig


class AgentRegistry:
    _agents: Dict[str, Type[Agent]] = {}

    @classmethod
    def register(cls, name: str):
        def wrapper(agent_cls: Type[Agent]):
            cls._agents[name] = agent_cls
            return agent_cls
        return wrapper

    @classmethod
    def get_agent(cls, name: str) -> Type[Agent]:
        return cls._agents.get(name)

    @classmethod
    def list_agents(cls) -> list:
        return list(cls._agents.keys())

    @classmethod
    def load_remote_agents(cls, config_path: str):
        """Carrega agentes remotos a partir de um arquivo JSON."""
        import json
        import os

        if not os.path.exists(config_path):
            return

        with open(config_path, "r", encoding="utf-8") as f:
            agents_cfg = json.load(f)

        for agent_def in agents_cfg:
            name = agent_def["name"]
            cfg = RemoteAgentConfig(
                name=name,
                description=agent_def.get("description", ""),
                webhook_url=agent_def["webhook_url"],
                http_method=agent_def.get("http_method", "POST"),
                headers=agent_def.get("headers", {}),
                timeout=agent_def.get("timeout", 30),
            )
            # Registra uma factory que cria uma nova instância com essa config
            cls._agents[name] = lambda config=cfg: RemoteAgent(config)