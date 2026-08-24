"""Orion MCP module - Model Context Protocol client + agent bridge."""
import sys
import asyncio

if sys.platform == "win32":
    try:
        from asyncio import WindowsProactorEventLoopPolicy
        asyncio.set_event_loop_policy(WindowsProactorEventLoopPolicy())
    except ImportError:
        pass

from src.mcp.client import MCPClient
from src.mcp.agent import MCPAgent
from src.mcp.manager import MCPManager

__all__ = ["MCPClient", "MCPAgent", "MCPManager"]