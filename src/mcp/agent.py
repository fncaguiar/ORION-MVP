"""MCPAgent - bridges external MCP tools as Orion agents."""
import json
from typing import Any, Dict, List, Optional

from src.agents.base import Agent, AgentConfig
from src.mcp.client import MCPClient


class MCPAgent(Agent):
    def __init__(self, client: MCPClient, tool_name: str, config: AgentConfig):
        super().__init__(config)
        self._client = client
        self._tool_name = tool_name

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        try:
            result = await self._client.call_tool(self._tool_name, params)
            return self._normalize_result(result)
        except Exception as e:
            return {"error": str(e), "tool": self._tool_name}

    def _normalize_result(self, result: Any) -> Dict[str, Any]:
        if isinstance(result, dict):
            return result
        if isinstance(result, (list, str, int, float, bool)):
            return {"result": result}
        try:
            return {"result": json.dumps(result, default=str)}
        except Exception:
            return {"result": str(result)}

    def __repr__(self):
        return f"<MCPAgent:{self._tool_name}>"

    @classmethod
    def from_client(cls, client: MCPClient, tool_name: str, description: str = "") -> "MCPAgent":
        name = f"mcp__{client.config.name}__{tool_name}"
        return cls(
            client=client,
            tool_name=tool_name,
            config=AgentConfig(
                name=name,
                description=description or f"MCP tool: {tool_name} (server: {client.config.name})",
                timeout=int(client.config.timeout),
            ),
        )

    @staticmethod
    def discover_tools(client: MCPClient) -> List["MCPAgent"]:
        tools = client.get_tool_signatures()
        return [
            MCPAgent(
                client=client,
                tool_name=t["name"],
                config=AgentConfig(
                    name=f"mcp__{client.config.name}__{t['name']}",
                    description=t.get("description", f"MCP tool: {t['name']}"),
                    timeout=int(client.config.timeout),
                ),
            )
            for t in tools
        ]