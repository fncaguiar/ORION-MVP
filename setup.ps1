# setup.ps1 - Cria toda a estrutura do Orion MVP
$root = "."

# Cria pastas
New-Item -Path "$root\src" -ItemType Directory -Force | Out-Null
New-Item -Path "$root\src\core" -ItemType Directory -Force | Out-Null
New-Item -Path "$root\src\agents" -ItemType Directory -Force | Out-Null
New-Item -Path "$root\src\orchestrator" -ItemType Directory -Force | Out-Null

# __init__.py vazios
@"
"@ | Out-File -FilePath "$root\src\__init__.py" -Encoding utf8
@"
"@ | Out-File -FilePath "$root\src\core\__init__.py" -Encoding utf8
@"
"@ | Out-File -FilePath "$root\src\agents\__init__.py" -Encoding utf8
@"
"@ | Out-File -FilePath "$root\src\orchestrator\__init__.py" -Encoding utf8

# ========== src/core/config.py ==========
@"
import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    # Primário – Anthropic
    PRIMARY_LLM_PROVIDER = os.getenv("PRIMARY_LLM_PROVIDER", "anthropic")
    PRIMARY_LLM_API_KEY = os.getenv("PRIMARY_LLM_API_KEY")
    PRIMARY_LLM_MODEL = os.getenv("PRIMARY_LLM_MODEL", "claude-3-5-sonnet-20240620")

    # Secundário – NVIDIA
    SECONDARY_LLM_PROVIDER = os.getenv("SECONDARY_LLM_PROVIDER", "nvidia_nim")
    SECONDARY_LLM_API_KEY = os.getenv("SECONDARY_LLM_API_KEY")
    SECONDARY_LLM_MODEL = os.getenv("SECONDARY_LLM_MODEL", "meta/llama-3.1-8b-instruct")
    SECONDARY_LLM_API_BASE = os.getenv("SECONDARY_LLM_API_BASE", "https://integrate.api.nvidia.com/v1")

    TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

settings = Settings()
"@ | Out-File -FilePath "$root\src\core\config.py" -Encoding utf8

# ========== src/core/llm.py ==========
@"
import litellm
from src.core.config import settings

class LLM:
    def __init__(
        self,
        api_key: str = None,
        model: str = None,
        provider: str = None,
        api_base: str = None,
    ):
        self.api_key = api_key or settings.PRIMARY_LLM_API_KEY
        self.provider = provider or settings.PRIMARY_LLM_PROVIDER
        self.model = model or settings.PRIMARY_LLM_MODEL
        self.api_base = api_base

    async def complete(self, prompt: str, max_tokens: int = 1024) -> str:
        if self.provider == "anthropic":
            model_name = f"anthropic/{self.model}"
        elif self.provider == "nvidia_nim":
            model_name = f"nvidia_nim/{self.model}"
        else:
            model_name = self.model

        kwargs = {
            "model": model_name,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens,
            "temperature": 0.2,
            "api_key": self.api_key,
        }

        if self.provider == "nvidia_nim" and self.api_base:
            kwargs["api_base"] = self.api_base

        response = await litellm.acompletion(**kwargs)
        return response.choices[0].message.content.strip()
"@ | Out-File -FilePath "$root\src\core\llm.py" -Encoding utf8

# ========== src/agents/base.py ==========
@"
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
"@ | Out-File -FilePath "$root\src\agents\base.py" -Encoding utf8

# ========== src/agents/registry.py ==========
@"
from typing import Dict, Type
from src.agents.base import Agent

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
"@ | Out-File -FilePath "$root\src\agents\registry.py" -Encoding utf8

# ========== src/agents/web_searcher.py ==========
@"
from typing import Any, Dict
from src.agents.base import Agent, AgentConfig
from src.agents.registry import AgentRegistry
from src.core.config import settings
from src.core.llm import LLM
import httpx

@AgentRegistry.register("web_searcher")
class WebSearcher(Agent):
    def __init__(self):
        super().__init__(AgentConfig(
            name="web_searcher",
            description="Busca informações na internet"
        ))
        self.tavily_key = settings.TAVILY_API_KEY
        self.agent_llm = LLM(
            api_key=settings.SECONDARY_LLM_API_KEY,
            model=settings.SECONDARY_LLM_MODEL,
            provider=settings.SECONDARY_LLM_PROVIDER,
            api_base=settings.SECONDARY_LLM_API_BASE,
        )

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
"@ | Out-File -FilePath "$root\src\agents\web_searcher.py" -Encoding utf8

# ========== src/agents/calendar_agent.py ==========
@"
from typing import Any, Dict
from src.agents.base import Agent, AgentConfig
from src.agents.registry import AgentRegistry

@AgentRegistry.register("calendar_agent")
class CalendarAgent(Agent):
    def __init__(self):
        super().__init__(AgentConfig(
            name="calendar_agent",
            description="Gerencia eventos no calendário"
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
                    {"summary": "Reunião de equipe", "start": "2026-07-28T10:00:00"},
                    {"summary": "Almoço com Ana", "start": "2026-07-29T12:00:00"}
                ]
            }
        return {"error": "Ação inválida"}
"@ | Out-File -FilePath "$root\src\agents\calendar_agent.py" -Encoding utf8

# ========== src/orchestrator/planner.py ==========
@"
import json
import re
from typing import List, Dict, Any
from pydantic import BaseModel
from src.core.llm import LLM
from src.agents.registry import AgentRegistry

class Step(BaseModel):
    agent: str
    params: Dict[str, Any]
    depends_on: List[int] = []

class Plan(BaseModel):
    steps: List[Step]

class Planner:
    def __init__(self, llm: LLM):
        self.llm = llm

    async def generate_plan(self, user_input: str, context: str) -> Plan:
        available = ", ".join(AgentRegistry.list_agents())
        prompt = f"""Você é um planejador de tarefas. Dada a mensagem do usuário e o contexto, 
decida quais agentes (ferramentas) devem ser acionados e em qual ordem.

Agentes disponíveis: {available}

Contexto atual: {context}

Mensagem do usuário: "{user_input}"

Retorne APENAS um JSON válido no formato:
{{
  "steps": [
    {{
      "agent": "nome_do_agente",
      "params": {{ "param1": "valor" }},
      "depends_on": []
    }}
  ]
}}

- Se dois agentes podem rodar em paralelo, deixe depends_on vazio.
- Se um agente depende do resultado de outro, coloque o índice (0,1,2...) no depends_on.
- Se nenhum agente for necessário, retorne steps vazio [].
"""
        response = await self.llm.complete(prompt, max_tokens=500)
        json_match = re.search(r'\{[\s\S]*\}', response)
        if json_match:
            plan_dict = json.loads(json_match.group(0))
            return Plan(**plan_dict)
        return Plan(steps=[])
"@ | Out-File -FilePath "$root\src\orchestrator\planner.py" -Encoding utf8

# ========== src/orchestrator/executor.py ==========
@"
import asyncio
from typing import Dict, Any
from src.agents.registry import AgentRegistry
from src.orchestrator.planner import Plan

class Executor:
    async def execute_plan(self, plan: Plan) -> Dict[int, Any]:
        results = {}

        async def run_step(idx: int, step):
            for dep_idx in step.depends_on:
                while dep_idx not in results:
                    await asyncio.sleep(0.1)

            agent_cls = AgentRegistry.get_agent(step.agent)
            if not agent_cls:
                results[idx] = {"error": f"Agente '{step.agent}' não encontrado"}
                return

            agent = agent_cls()
            try:
                res = await asyncio.wait_for(
                    agent.execute(step.params),
                    timeout=agent.config.timeout
                )
                results[idx] = res
            except Exception as e:
                results[idx] = {"error": str(e)}

        tasks = [run_step(i, step) for i, step in enumerate(plan.steps)]
        await asyncio.gather(*tasks)
        return results
"@ | Out-File -FilePath "$root\src\orchestrator\executor.py" -Encoding utf8

Write-Host "✅ Estrutura do Orion criada com sucesso!" -ForegroundColor Green