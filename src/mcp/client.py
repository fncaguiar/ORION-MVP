"""MCPClient - wraps mcp.Client for stdio, SSE, or in-memory connections."""
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field

from mcp import Client
from mcp.client.stdio import stdio_client, StdioServerParameters
from mcp.client.sse import sse_client


@dataclass
class MCPServerConfig:
    name: str
    transport: str = "stdio"
    command: Optional[str] = None
    args: List[str] = field(default_factory=list)
    env: Optional[Dict[str, str]] = None
    cwd: Optional[str] = None
    url: Optional[str] = None
    timeout: float = 30.0


class MCPClient:
    def __init__(self, config: MCPServerConfig):
        self.config = config
        self._client = None
        self._client_ctx = None
        self._connected = False
        self._tools: List[Dict[str, Any]] = []
        self._server_name = ""

    async def connect(self):
        if self._connected:
            return

        if self.config.transport == "stdio":
            params = StdioServerParameters(
                command=self.config.command,
                args=self.config.args or [],
                env=self.config.env,
                cwd=self.config.cwd,
            )
            self._client = Client(stdio_client(params), read_timeout_seconds=self.config.timeout)
        elif self.config.transport == "sse":
            self._client = Client(
                sse_client(url=self.config.url),
                read_timeout_seconds=self.config.timeout,
            )
        elif self.config.transport == "memory":
            raise ValueError("Memory transport requires passing a server object. Use connect_to_server().")
        else:
            raise ValueError(f"Unsupported transport: {self.config.transport}")

        self._client_ctx = await self._client.__aenter__()
        self._connected = True

        caps = await self._client.list_tools()
        self._tools = [tool.model_dump() for tool in caps.tools]
        self._server_name = self.config.name

    async def connect_to_server(self, mcp_server):
        self._client = Client(mcp_server)
        self._client_ctx = await self._client.__aenter__()
        self._connected = True

        caps = await self._client.list_tools()
        self._tools = [tool.model_dump() for tool in caps.tools]
        self._server_name = self.config.name

    async def disconnect(self):
        if self._client and self._connected:
            try:
                await self._client.__aexit__(None, None, None)
            except Exception:
                pass
            self._connected = False
            self._tools = []
            self._client_ctx = None

    async def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Any:
        if not self._connected:
            raise RuntimeError("MCPClient not connected. Call connect() first.")
        result = await self._client.call_tool(tool_name, arguments)
        if result.structured_content:
            return result.structured_content
        return result.content

    async def list_tools(self) -> List[Dict[str, Any]]:
        if not self._connected:
            raise RuntimeError("MCPClient not connected.")
        return self._tools

    def get_tool_signatures(self) -> List[Dict[str, Any]]:
        return [
            {
                "name": t.get("name", ""),
                "description": t.get("description", ""),
                "inputSchema": t.get("inputSchema", {}),
                "server": self._server_name,
            }
            for t in self._tools
        ]

    @property
    def is_connected(self) -> bool:
        return self._connected

    @property
    def tool_count(self) -> int:
        return len(self._tools)