"""Agente Advogado: ataca o plano e propõe alternativas."""
from src.core.llm import FallbackLLM
from src.core.config import settings


class AdvocateAgent:
    def __init__(self):
        self.llm = FallbackLLM(settings.AGENT_FALLBACKS["advocate"])

    async def challenge(self, user_input: str, plan: dict, context: str) -> str:
        prompt = f"""Você é o ADVOGADO DO DIABO do Orion. Sua função é atacar o plano e propor alternativas.
        
CONTEXTO DO USUÁRIO:
{context}

SOLICITAÇÃO DO USUÁRIO:
{user_input}

PLANO PROPOSTO:
{plan}

ATAQUE AO PLANO (responda em português, aponte fraquezas e sugira alternativas em até 3 frases):
"""
        return await self.llm.complete(prompt, max_tokens=300)