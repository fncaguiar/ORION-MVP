"""Router de ferramentas e MCP."""
from fastapi import APIRouter, Depends
from typing import List, Dict, Any

from src.core.auth import get_current_user, User
from src.mcp.manager import MCPManager
from src.orchestrator.tool_caller import ToolCaller
from src.core.llm import get_primary_llm

router = APIRouter(prefix="/tools", tags=["tools"])


@router.get("/chat")
async def list_chat_tools(current_user = Depends(get_current_user)):
    caller = ToolCaller(get_primary_llm(), None)
    tools = caller.get_available_tools()
    return {
        "tools": tools,
        "total": len(tools),
        "note": "Estas são as tools disponíveis para o ToolCaller no endpoint /chat",
    }


@router.get("/mcp/servers")
async def list_mcp_servers():
    from src.mcp.manager import MCPManager
    return {
        "servers": [],
        "total_tools": 0,
        "tools": [],
    }


@router.get("/mcp/agents")
async def list_mcp_agents():
    return {
        "agents": [],
        "total": 0,
    }