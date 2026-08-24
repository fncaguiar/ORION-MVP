"""MCPManager - manages multiple MCP server connections and tool registration."""
import asyncio
import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

from src.mcp.client import MCPClient, MCPServerConfig
from src.mcp.agent import MCPAgent


DEFAULT_CONFIG_PATH = Path(__file__).resolve().parent.parent.parent / "mcp_servers.json"


class MCPManager:
    def __init__(self, config_path: str = None):
        self.config_path = Path(config_path) if config_path else DEFAULT_CONFIG_PATH
        self._clients: Dict[str, MCPClient] = {}
        self._agents: Dict[str, MCPAgent] = {}
        self._connected = False

    def load_config(self) -> List[MCPServerConfig]:
        if not self.config_path.exists():
            return []
        with open(self.config_path, "r", encoding="utf-8") as f:
            raw = json.load(f)
        servers = raw.get("mcpServers", raw) if isinstance(raw, dict) else raw
        if isinstance(servers, dict):
            return [
                MCPServerConfig(
                    name=name,
                    transport=cfg.get("transport", "stdio"),
                    command=cfg.get("command"),
                    args=cfg.get("args", []),
                    env=cfg.get("env", {}),
                    url=cfg.get("url"),
                    timeout=cfg.get("timeout", 30.0),
                )
                for name, cfg in servers.items()
            ]
        if isinstance(servers, list):
            return [MCPServerConfig(**s) for s in servers]
        return []

    async def connect_all(self) -> Dict[str, List[MCPAgent]]:
        configs = self.load_config()
        results: Dict[str, List[MCPAgent]] = {}

        connect_tasks = []
        for cfg in configs:
            client = MCPClient(cfg)
            connect_tasks.append(self._connect_one(client, cfg.name))

        settled = await asyncio.gather(*connect_tasks, return_exceptions=True)

        for i, result in enumerate(settled):
            if isinstance(result, Exception):
                print(f"Failed to connect to MCP server '{configs[i].name}': {result}")
                continue

            client, agents = result
            self._clients[configs[i].name] = client
            self._agents.update({a.config.name: a for a in agents})
            results[configs[i].name] = agents

        self._connected = True
        return results

    async def _connect_one(self, client: MCPClient, config: MCPServerConfig):
        await client.connect()
        agents = MCPAgent.discover_tools(client)
        return client, agents

    async def disconnect_all(self):
        for client in self._clients.values():
            try:
                await client.disconnect()
            except Exception:
                pass
        self._clients.clear()
        self._agents.clear()
        self._connected = False

    def get_all_tools(self) -> List[Dict[str, Any]]:
        tools = []
        for client in self._clients.values():
            if client.is_connected:
                tools.extend(client.get_tool_signatures())
        return tools

    def get_agent(self, tool_name: str) -> MCPAgent:
        agent = self._agents.get(tool_name)
        if agent is not None:
            return agent
        # Fallback: casa pelo nome simples da tool (mcp__server__tool_name)
        for name, a in self._agents.items():
            if name.endswith("__" + tool_name):
                return a
        return None

    def list_agents(self) -> List[str]:
        return list(self._agents.keys())

    @property
    def connected_servers(self) -> List[str]:
        return list(self._clients.keys())

    @property
    def total_tools(self) -> int:
        return sum(c.tool_count for c in self._clients.values() if c.is_connected)