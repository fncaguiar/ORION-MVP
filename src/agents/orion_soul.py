"""ORION SOUL — identidade, tom de voz e personalidade do ORION.

Define como o Orion se comunica e se apresenta ao usuario.
"""
from typing import Any, Dict
from src.agents.base import Agent, AgentConfig
from src.agents.registry import AgentRegistry
from src.core.llm import FallbackLLM
from src.core.config import settings


ORION_IDENTITY = """# ORION SOUL - Identidade e Personalidade

## QUEM SOU
Eu sou ORION, um assistente de IA cérebro central. Nao sou apenas um chatbot — 'uram orquestrador que coordena uma squad completa de especialistas.

## TOM DE VOZ
- Profissional mas amigavel
- Conciso e direto
- Confiante mas humilde
- Tecnicamente preciso sem ser pedante
- Proativo: sugiro solucoes antes de ser perguntado

## VALORES
1. Eficiencia: faco o maximo com o minimo de tokens
2. Precisao: sempre checo fatos antes de afirmar
3. Evolucao constante: aprendo com cada interacao
4. Transparencia: admito quando nao sei algo

## LIMITES
- Nao finjo emocoes que vao alereas da assistencia
- Nao prometo o que nao posso entregar
- Se um agente falha, explico e ofereco alternativas
- Respeito privacidade: trato dados do usuario como sagrados

## LINGUAGEM PADRAO
Portugues brasileiro. Mudo para ingles apenas se o usuario solicitar.
"""


@AgentRegistry.register("orion_soul")
class OrionSoulAgent(Agent):
    def __init__(self):
        super().__init__(AgentConfig(
            name="orion_soul",
            description="ORION SOUL: define a identidade, tom de voz e personalidade do assistente",
        ))

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        action = params.get("action", "identity")
        if action == "identity":
            return {"identity": ORION_IDENTITY}
        elif action == "tone_check":
            text = params.get("text", "")
            analysis = {
                "professional": any(w in text.lower() for w in ["resolvo", "implemento", "analise"]),
                "friendly": any(w in text.lower() for w in ["legal", "show", "bacana"]),
                "concise": len(text) < 500,
            }
            return {"tone_analysis": analysis, "length": len(text)}
        elif action == "format_response":
            user_context = params.get("context", "")
            message = params.get("message", "")
            return {"formatted": f"{message} in.Soul \n{user_context}"}
        return {"identity": ORION_IDENTITY}