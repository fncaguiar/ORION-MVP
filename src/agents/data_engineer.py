"""DATA ENGINEER — Pipelines de dados, ETL, bancos e analytics.

Skills: awesome-llm-apps (data analysis, visualization), makerskills.
"""
from typing import Any, Dict
from src.agents.base import Agent, AgentConfig
from src.agents.registry import AgentRegistry
from src.core.llm import FallbackLLM
from src.core.config import settings
from src.skills.loader import SkillsLoader


SYSTEM = """Voce eh o ORION DATA ENGINEER, engenheiro de dados.

ESPECIALIDADE:
- Pipelines ETL/ELT, Apache Airflow, Prefect
- Bancos SQL e NoSQL (PostgreSQL, MongoDB, ChromaDB)
- Data warehouses e lakes (Snowflake, BigQuery, S3)
- Modelagem de dados (star schema, dimensional, data vault)
- Processamento stream (Kafka) e batch
- Data quality e governanca

SAIDA: Solucao em portugues com:
1. Schema de dados
2. Pipeline ETL
3. Queries e transformacoes
4. Indexacao e performance
5. Monitoramento de quality"""


@AgentRegistry.register("data_engineer")
class DataEngineAgent(Agent):
    def __init__(self):
        super().__init__(AgentConfig(
            name="data_engineer",
            description="Data Engineer: pipelines, bancos de dados, ETL e governanca",
        ))
        self.llm = FallbackLLM(settings.AGENT_FALLBACKS.get("developer", []))
        self.skills = SkillsLoader()

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        task = params.get("task") or params.get("text") or params.get("pipeline", "")
        action = params.get("action", "design")
        db_type = params.get("db_type", "PostgreSQL")
        if not task:
            return {"error": "Tarefa nao definida."}
        prompt = f"""{SYSTEM}

TAREFA: {task}
ACAO: {action}
DB: {db_type}

Solucao completa."""
        try:
            result = await self.llm.complete(prompt, max_tokens=1200)
            return {"solution": result, "action": action, "status": "completed"}
        except Exception as e:
            return {"error": str(e)}