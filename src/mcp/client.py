"""MCPClient - wraps mcp.Client for stdio, SSE, or in-memory connections with sandboxing."""
import os
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field

from mcp import Client
from mcp.client.stdio import stdio_client, StdioServerParameters
from mcp.client.sse import sse_client


class PathSandbox:
    """Sandbox para proteção contra path traversal em ferramentas MCP."""
    
    def __init__(self, allowed_paths: List[str], blocked_paths: List[str]):
        self.allowed_paths = [os.path.abspath(p) for p in allowed_paths]
        self.blocked_paths = [os.path.abspath(p) for p in blocked_paths]
    
    def validate_path(self, path: str, base_dir: Optional[str] = None) -> str:
        """Valida e normaliza caminho, impedindo path traversal."""
        if not path:
            raise ValueError("Caminho vazio")
        
        # Resolver caminho relativo
        if base_dir and not os.path.isabs(path):
            path = os.path.join(base_dir, path)
        
        # Normalizar caminho (resolve .. e .)
        abs_path = os.path.abspath(os.path.normpath(path))
        
        # Verificar se está em caminho bloqueado
        for blocked in self.blocked_paths:
            try:
                if os.path.commonpath([abs_path, blocked]) == blocked:
                    raise PermissionError(f"Acesso negado: caminho bloqueado '{blocked}'")
            except ValueError:
                pass
        
        # Verificar se está em caminho permitido (se houver lista de permitidos)
        if self.allowed_paths:
            allowed = False
            for allowed in self.allowed_paths:
                try:
                    if os.path.commonpath([abs_path, allowed]) == allowed:
                        allowed = True
                        break
                except ValueError:
                    pass
            if not allowed:
                raise PermissionError(f"Caminho fora da área permitida: {abs_path}")
        
        # Verificar path traversal (..)
        if ".." in path.split(os.sep):
            # Permitir .. apenas se não sair da base
            if base_dir:
                try:
                    rel = os.path.relpath(abs_path, os.path.abspath(base_dir))
                    if rel.startswith(".."):
                        raise PermissionError(f"Path traversal detectado: {path}")
                except ValueError:
                    pass
        
        return abs_path
    
    def validate_tool_args(self, tool_name: str, arguments: Dict[str, Any], base_dir: Optional[str] = None) -> Dict[str, Any]:
        """Valida argumentos de ferramentas que acessam arquivos."""
        validated = arguments.copy()
        
        # Mapear parâmetros comuns de caminho
        path_params = ["path", "filepath", "directory", "dir", "file", "filename", "path"]
        
        for param in path_params:
            if param in validated:
                validated[param] = self.validate_path(validated[param], base_dir)
        
        return validated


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
    # Sandboxing configuration
    allowed_paths: List[str] = field(default_factory=list)  # Diretórios permitidos para acesso
    blocked_paths: List[str] = field(default_factory=lambda: ["/etc", "/root", "/boot", "/sys", "/proc", "C:\\Windows", "C:\\Program Files", "C:\\Program Files (x86)"])  # Caminhos bloqueados


class MCPClient:
    def __init__(self, config: MCPServerConfig):
        self.config = config
        self._client = None
        self._client_ctx = None
        self._connected = False
        self._tools: List[Dict[str, Any]] = []
        self._server_name = ""
        self._sandbox = PathSandbox(config.allowed_paths, config.blocked_paths)
    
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
        
        # Validar argumentos com sandbox
        validated_args = self._sandbox.validate_tool_args(tool_name, arguments, self.config.cwd)
        
        result = await self._client.call_tool(tool_name, validated_args)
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


from mcp import Client
from mcp.client.stdio import stdio_client, StdioServerParameters
from mcp.client.sse import sse_client
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field
import os