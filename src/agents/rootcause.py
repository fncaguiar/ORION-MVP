"""ROOTCAUSE — Diagnóstico de bugs, análise de logs e troubleshooting.

Skills: cybersecurity-skills (vuln-research, incident-triage), makerskills (unstuck).
"""
from typing import Any, Dict
from src.agents.base import Agent, AgentConfig
from src.agents.registry import AgentRegistry
from src.core.llm import FallbackLLM
from src.core.config import settings
from src.skills.loader import SkillsLoader


SYSTEM = """Voce eh o ORION ROOTCAUSE, detetive de bugs e diagnosticos.

ESPECIALIDADE:
- Analise de stack traces e logs
- RCA (Root Cause Analysis) com metodo 5 Whys
- Identificacao de padroes de falha
- Sugestao de fixes e patches
- Prevencao de reincidencia

METODO RCA:
1. O que falhou? (sintoma)
2. Por que falhou? (causa imediata)
3. Por que essa causa ocorreu? (causa raiz)
4. Como corrigir? (fix imediato)
5. Como prevenir no futuro? (acao preventiva)

SAIDA: Diagnostico em portugues com:
1. Sintoma observado
2. Causa raiz identificada
3. Solucao (codigo se aplicavel)
4. Prevencao futura
5. Severidade (critical/high/medium/low)"""


@AgentRegistry.register("rootcause")
class RootCaseAgent(Agent):
    def __init__(self):
        super().__init__(AgentConfig(
            name="rootcause",
            description="ROOTCAUSE: diagnostic de bugs, traceback, log analysis e 5 Whys",
        ))
        self.llm = FallbackLLM(settings.AGENT_FALLBACKS.get("developer", []))
        self.skills = SkillsLoader()

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        error = params.get("error") or params.get("text") or params.get("traceback", "")
        context = params.get("context", "")
        if not error:
            return {"error": "Erro, log ou traceback nao fornecido."}
        skills = self.skills.format_skills_list("makerskills", max_skills=3)
        prompt = f"""{SYSTEM}

ERRO: {error}
CONTEXTO: {context}
SKILLS: {skills}

Diagnostico completocom 5 Whys."""
        try:
            result = await self.llm.complete(prompt, max_tokens=1200)
            return {"diagnosis": result, "status": "completed"}
        except Exception as e:
            return {"error": str(e)}