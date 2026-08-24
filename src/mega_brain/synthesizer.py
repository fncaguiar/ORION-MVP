"""Agente Sintetizador: integra críticas e ataques na solução final."""
from src.core.llm import FallbackLLM
from src.core.config import settings


class SynthesizerAgent:
    def __init__(self):
        self.llm = FallbackLLM(settings.AGENT_FALLBACKS["synthesizer"])

    async def integrate(
        self,
        user_input: str,
        original_plan: dict,
        critic_view: str,
        advocate_view: str,
        context: str
    ) -> str:
        prompt = f"""Você é o SINTETIZADOR do Orion. Integre as perspectivas na melhor solução.
        
CONTEXTO DO USUÁRIO:
{context}

SOLICITAÇÃO DO USUÁRIO:
{user_input}

PLANO ORIGINAL:
{original_plan}

VISÃO DO CRÍTICO:
{critic_view}

VISÃO DO ADVOGADO:
{advocate_view}

SÍNTESE FINAL (responda em português, integre o melhor de cada visão em um plano refinado, até 4 frases):
"""
        return await self.llm.complete(prompt, max_tokens=400)