"""DEVELOPER — Programacao e implementacao com acesso a skills de codigo e MCP tools."""
from typing import Any, Dict
from src.agents.base import Agent, AgentConfig
from src.agents.registry import AgentRegistry
from src.core.llm import FallbackLLM
from src.core.config import settings
from src.skills.loader import SkillsLoader


DEFAULT_SKILL_CATEGORIES = ["makerskills", "awesome-llm-apps"]
DEFAULT_MCP_TOOLS = [
    "mcp__orion-system-tools__read_file",
    "mcp__orion-system-tools__search_files",
]


SYSTEM = """Voce eh o ORION DEVELOPER, engenheiro de software senior full-stack.

ESPECIALIDADE:
- Python, JavaScript/TypeScript, React, Node.js, FastAPI
- Bancos SQL e NoSQL (PostgreSQL, MongoDB, ChromaDB)
- Desenvolvimento web full-stack
- Testes automatizados, CI/CD
- Clean Code, SOLID, DRY, KISS

PROCESSO:
1. Analisar requerimento
2. Buscar padroes em skills disponiveis
3. Gerar codigo ou solucao
4. Validar qualidade
5. Entregar com documentacao

FORMATO DE SAIDA: portugues, codigo limpo e funcional."""


@AgentRegistry.register("developer")
class DeveloperAgent(Agent):
    def __init__(self):
        super().__init__(AgentConfig(
            name="developer",
            description="Desenvolva softwares full-stack: implementacao, refatoracao, testes e integracao",
        ))
        self.llm = FallbackLLM(settings.AGENT_FALLBACKS.get("developer", []))
        self.skills = SkillsLoader()

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        task = params.get("task") or params.get("text") or params.get("code", "")
        context = params.get("context", "")
        language = params.get("language", "Python")
        action = params.get("action", "implement")

        if not task:
            return {"error": "Tarefa de desenvolvimento nao fornecida."}

        # Buscar skills relevantes para código
        relevant_skills_list = []
        for category in DEFAULT_SKILL_CATEGORIES:
            skills_text = self.skills.format_skills_list(category)
            if skills_text and "Nenhuma habilidade" not in skills_text:
                relevant_skills_list.append(f"[{category}]:\n{skills_text}")

        skills_context = "\n\n".join(relevant_skills_list[:3]) or "Nenhum skill relevante encontrada."

        prompt = f"""{SYSTEM}

TAREFA: {task}
LINGUAGEM: {language}
ACAO: {action}
CONTEXTO: {context}

SKILLS DISPONIVEIS:
{skills_context}

MCP TOOLS: {', '.join(DEFAULT_MCP_TOOLS)}

Produza a solucao."""

        try:
            result = await self.llm.complete(prompt, max_tokens=2000)
            return {"solution": result, "status": "completed", "action": action}
        except Exception as e:
            return {"error": str(e)}