"""ORION SQUAD — Architeto de sistemas: design de arquitetura, modelagem e stack."""
import re
import json
from typing import Any, Dict, List

from src.agents.base import Agent, AgentConfig
from src.agents.registry import AgentRegistry
from src.core.llm import FallbackLLM
from src.core.config import settings
from src.skills.loader import SkillsLoader


SYSTEM = """Voce eh o ORION ARCHITECT, arquiteto de software.

ESPECIALIDADE: design de arquitetura, modelagem C4/UML, escolha de stack, SOLID, DDD, cloud (AWS/GCP/Azure), definicao de contratos API.

SAIDA: Relatorio em portugues profissional com: Resumo Executivo, Arquitetura Proposta, Stack, Contratos API, Riscos e Mitigacoes."""


@AgentRegistry.register("architect")
class ArchitectAgent(Agent):
    def __init__(self):
        super().__init__(AgentConfig(
            name="architect",
            description="Arquiteto de sistemas: design de arquitetura, modelagem, stack tecnico e trade-offs",
        ))
        self.llm = FallbackLLM(settings.AGENT_FALLBACKS.get("analyst", []))
        self.skills = SkillsLoader()

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        requirement = params.get("requirement") or params.get("text") or params.get("project", "")
        context = params.get("context", "")
        constraints = params.get("constraints", [])

        if not requirement:
            return {"error": "Requerimento de projeto nao fornecido."}

        skills_list = self.skills.format_skills_list(max_skills=5)
        prompt = f"""{SYSTEM}

Requerimento: {requirement}
Contexto: {context}
Restricoes: {constraints}
Skills disponiveis: {skills_list}

Produza a arquitetura completa."""

        try:
            result = await self.llm.complete(prompt, max_tokens=1500)
            return {"architecture": result, "status": "completed"}
        except Exception as e:
            return {"error": str(e)}