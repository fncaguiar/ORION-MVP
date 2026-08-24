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
        prompt = f"""VocÃª Ã© um planejador de tarefas. Dada a mensagem do usuÃ¡rio e o contexto, 
decida quais agentes (ferramentas) devem ser acionados e em qual ordem.

Agentes disponÃ­veis: {available}

Contexto atual: {context}

Mensagem do usuÃ¡rio: "{user_input}"

Retorne APENAS um JSON vÃ¡lido no formato:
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
- Se um agente depende do resultado de outro, coloque o Ã­ndice (0,1,2...) no depends_on.
- Se nenhum agente for necessÃ¡rio, retorne steps vazio [].
"""
        response = await self.llm.complete(prompt, max_tokens=500)
        json_match = re.search(r'\{[\s\S]*\}', response)
        if json_match:
            plan_dict = json.loads(json_match.group(0))
            return Plan(**plan_dict)
        return Plan(steps=[])
