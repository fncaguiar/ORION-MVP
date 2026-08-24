"""Agente Crítico: audita lógica e identifica falhas no plano."""
from src.core.llm import FallbackLLM
from src.core.config import settings


class CriticAgent:
    def __init__(self):
        self.llm = FallbackLLM(settings.AGENT_FALLBACKS["critic"])

    async def analyze(self, user_input: str, plan: dict, context: str) -> str:
        prompt = f"""Você é o CRÍTICO do Orion. Sua função é auditar a lógica e identificar falhas.
        
CONTEXTO DO USUÁRIO:
{context}

SOLICITAÇÃO DO USUÁRIO:
{user_input}

PLANO PROPOSTO:
{plan}

ANÁLISE CRÍTICA (responda em português, aponte falhas, inconsistências e riscos em até 3 frases):
"""
        return await self.llm.complete(prompt, max_tokens=300)