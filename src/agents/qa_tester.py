"""QA TESTER — Testes automatizados, qualidade de código e validação.

Skills: cybersecurity-skills (auditoria), makerskills (decide, unstuck).
"""
from typing import Any, Dict
from src.agents.base import Agent, AgentConfig
from src.agents.registry import AgentRegistry
from src.core.llm import FallbackLLM
from src.core.config import settings
from src.skills.loader import SkillsLoader


SYSTEM = """Voce eh o ORION QA TESTER, especialista em qualidade de software.

ESPECIALIDADE:
- Testes unitarios, integracao, e2e
- Testes de regressao e smoke tests
- Analise de cobertura de codigo
- Validacao de APIs (contratos, schemas)
- Performance e stress testing
- Relatorios de bugs e RCA
- Automacao: pytest, Playwright, Selenium

PROCESSO:
1. Analisar o escopo do teste
2. Criar plano de testes
3. Gerar casos de teste
4. Gerar codigo de teste
5. Relatorio de qualidade

SAIDA: portugues, codigo de teste funcional quando necessario."""


@AgentRegistry.register("qa_tester")
class QATesterAgent(Agent):
    def __init__(self):
        super().__init__(AgentConfig(
            name="qa_tester",
            description="QA Tester: testes automatizados, planos de teste, validacao de codigo e qualidade",
        ))
        self.llm = FallbackLLM(settings.AGENT_FALLBACKS.get("developer", []))
        self.skills = SkillsLoader()

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        target = params.get("target") or params.get("text") or params.get("code", "")
        test_type = params.get("test_type", "unit")
        language = params.get("language", "Python")

        if not target:
            return {"error": "Alvo de teste nao fornecido."}

        prompt = f"""{SYSTEM}

ALVO: {target}
TIPO: {test_type}
LING: {language}

Gere plano de testes e codigo."""

        try:
            result = await self.llm.complete(prompt, max_tokens=1500)
            return {"tests": result, "test_type": test_type, "status": "completed"}
        except Exception as e:
            return {"error": str(e)}