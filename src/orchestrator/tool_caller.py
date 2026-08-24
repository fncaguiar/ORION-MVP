"""ToolCaller - multi-turn tool calling loop with function calling support."""
import json
from typing import Any, Dict, List, Optional

from src.core.llm import LLM
from src.agents.registry import AgentRegistry
from src.mcp.manager import MCPManager


MAX_TOOL_ROUNDS = 8


class ToolCaller:
    def __init__(self, llm: LLM, mcp_manager: Optional[MCPManager] = None):
        self.llm = llm
        self.mcp_manager = mcp_manager

    def get_available_tools(self) -> List[Dict[str, Any]]:
        tools = []
        seen = set()

        # Agentes internos registrados
        for name in AgentRegistry.list_agents():
            if name in seen or name.startswith("mcp__"):
                continue
            agent_cls = AgentRegistry.get_agent(name)
            if agent_cls is None:
                continue
            if hasattr(agent_cls, 'config'):
                cfg = agent_cls.config
            elif isinstance(agent_cls, dict):
                cfg = agent_cls
            else:
                continue
            tools.append({
                "name": name,
                "description": getattr(cfg, 'description', '') or cfg.get('description', ''),
                "inputSchema": {
                    "type": "object",
                    "properties": {"params": {"type": "object", "description": "Parameters for the agent"}},
                },
            })
            seen.add(name)

        # Tools MCP do manager
        if self.mcp_manager:
            mcp_tools = self.mcp_manager.get_all_tools()
            for t in mcp_tools:
                name = t.get("name", "")
                if name in seen:
                    continue
                tools.append(t)
                seen.add(name)

        return tools

    async def execute_tool(self, tool_name: str, arguments: Dict[str, Any]) -> str:
        agent_cls = AgentRegistry.get_agent(tool_name)
        if agent_cls is None and self.mcp_manager:
            agent_cls = self.mcp_manager.get_agent(tool_name)
        if agent_cls is None:
            return json.dumps({"error": f"Agent '{tool_name}' not found."})

        try:
            if isinstance(agent_cls, type):
                agent = agent_cls()
            else:
                agent = agent_cls
            result = await agent.execute(arguments)
            return json.dumps(result, ensure_ascii=False, default=str)
        except Exception as e:
            return json.dumps({"error": str(e), "tool": tool_name})

    async def run(self, user_input: str, system_prompt: str = "",
                  context: str = "", user_name: str = "User",
                  max_rounds: int = MAX_TOOL_ROUNDS) -> Dict[str, Any]:
        tools = self.get_available_tools()
        tool_names = [t["name"] for t in tools]

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})

        user_content = user_input
        if context:
            user_content = f"Contexto:\n{context}\n\nUsuário: {user_input}"
        messages.append({"role": "user", "content": user_content})

        rounds = 0
        all_tool_calls = []
        final_response = ""

        while rounds < max_rounds:
            rounds += 1
            response = await self.llm.tool_complete(messages, tools)

            tool_calls = response.get("tool_calls", [])
            text_content = response.get("content", "")

            if tool_calls:
                messages.append({
                    "role": "assistant",
                    "content": text_content or None,
                    "tool_calls": tool_calls,
                })
                all_tool_calls.extend(tool_calls)

                for tc in tool_calls:
                    tool_name = tc["name"]
                    tool_args = tc.get("input", tc.get("arguments", {}))

                    print(f"  [ToolCaller] Chamando: {tool_name}({json.dumps(tool_args, ensure_ascii=False)[:200]})")
                    tool_result = await self.execute_tool(tool_name, tool_args)

                    messages.append({
                        "role": "tool",
                        "tool_call_id": tc.get("id", ""),
                        "content": tool_result,
                    })
            else:
                final_response = text_content or ""
                break

        if not final_response:
            final_response = await self.llm.complete(
                prompt=f"Resuma esta conversa para o usuário {user_name}. A resposta foi coletada de múltiplas ferramentas: {json.dumps(all_tool_calls, ensure_ascii=False)[:500]}",
                max_tokens=512,
            )

        return {
            "response": final_response,
            "tool_calls": all_tool_calls,
            "rounds": rounds,
        }