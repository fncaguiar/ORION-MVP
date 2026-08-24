"""OrionAssistant — Agente principal que coordena tools, memória e Mega Brain."""
import json
from typing import Any, Dict, List, Optional

from src.core.llm import LLM
from src.agents.base import Agent, AgentConfig
from src.agents.registry import AgentRegistry
from src.orchestrator.tool_caller import ToolCaller
from src.mcp.manager import MCPManager
from src.memory.long_term import LongTermMemory
from src.memory.short_term import ShortTermMemory
from src.memory.structured import StructuredMemory


SYSTEM_PROMPT = """Você é ORION, um assistente de IA completo e proativo.

CAPACIDADES:
- Usar ferramentas (tools) para buscar informações, ler arquivos, consultar sistema
- Acessar memória pessoal do usuário (fatos, histórico de conversas)
- Pesquisar na web quando necessário
- Responder de forma natural, amigável e em português

DIRETRIZES:
1. Se o usuário perguntar algo que requer ferramentas (buscar arquivo, info do sistema, web), USE as tools disponíveis
2. Consulte os fatos pessoais antes de responder perguntas sobre o usuário
3. Seja conciso mas completo — não enrole
4. Sempre responda em português brasileiro
5. Se uma tool falhar, tente outra abordagem ou explique o problema ao usuário
"""


@AgentRegistry.register("orion_assistant")
class OrionAssistant(Agent):
    def __init__(
        self,
        llm: LLM = None,
        mcp_manager: MCPManager = None,
        long_term: LongTermMemory = None,
        short_term: ShortTermMemory = None,
        structured: StructuredMemory = None,
    ):
        super().__init__(AgentConfig(
            name="orion_assistant",
            description="Assistente principal ORION com suporte a ferramentas, memória e raciocínio multi-turn",
        ))
        self.llm = llm
        self.mcp_manager = mcp_manager
        self.long_term = long_term
        self.short_term = short_term
        self.structured = structured

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        user_input = params.get("text") or params.get("input") or params.get("query", "")
        user_name = params.get("user_name", "User")
        use_mega_brain = params.get("use_mega_brain", False)

        if not user_input:
            return {"error": "Nenhum texto de entrada fornecido."}

        context = ""
        if self.structured:
            try:
                facts = await self.structured.get_all_facts()
                if facts:
                    context += "FATOS PESSOAIS:\n" + "\n".join(
                        f"- {f['category']}/{f['key']}: {f['value']}" for f in facts
                    ) + "\n\n"
            except Exception:
                pass

        if self.short_term:
            try:
                recent = self.short_term.get_context()
                if recent and recent != "Nenhuma conversa recente.":
                    context += f"CONVERSA RECENTE:\n{recent}\n\n"
            except Exception:
                pass

        if self.long_term:
            try:
                memories = await self.long_term.retrieve_context(user_input, k=3)
                if memories and memories != "Nenhuma memória relacionada.":
                    context += f"MEMÓRIAS RELACIONADAS:\n{memories}\n\n"
            except Exception:
                pass

        try:
            caller = ToolCaller(self.llm, self.mcp_manager)

            system_prompt = SYSTEM_PROMPT
            if context:
                system_prompt += f"\n\nCONTEXTO ATUAL DO USUÁRIO:\n{context}"

            result = await caller.run(
                user_input=user_input,
                system_prompt=system_prompt,
                context=context,
                user_name=user_name,
            )

            response_text = result["response"]
            tool_calls = result.get("tool_calls", [])
            rounds = result.get("rounds", 0)

        except Exception as e:
            response_text = f"Erro ao processar com tool calling: {e}. Tentando fallback..."
            try:
                response_text = await self.llm.complete(
                    f"{SYSTEM_SYSTEM}\n\nCONTEXTO:\n{context}\n\nUSUÁRIO: {user_input}\n\nResponda em português:"
                )
            except Exception:
                pass
            tool_calls = []
            rounds = 0

        mega_brain_result = None
        if use_mega_brain and hasattr(self, '_mega_brain') and self._mega_brain:
            try:
                mega_brain_result = await self._mega_brain.debate(
                    user_input,
                    {"tool_calls": tool_calls, "rounds": rounds},
                    context,
                )
            except Exception:
                pass

        return {
            "response": response_text,
            "tool_calls": tool_calls,
            "rounds": rounds,
            "context_used": True if context else False,
            "mega_brain": mega_brain_result,
        }

    def inject_llm(self, llm: LLM):
        self.llm = llm

    def inject_memory(
        self,
        long_term: LongTermMemory,
        short_term: ShortTermMemory,
        structured: StructuredMemory,
    ):
        self.long_term = long_term
        self.short_term = short_term
        self.structured = structured

    def inject_mcp(self, mcp_manager: MCPManager):
        self.mcp_manager = mcp_manager