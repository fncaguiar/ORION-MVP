"""Router de chat e conversação."""
from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime

from src.core.auth import get_current_user, User
from src.core.config import settings
from src.core.llm import LLM, get_primary_llm
from src.orchestrator.planner import Planner
from src.orchestrator.executor import Executor
from src.orchestrator.tool_caller import ToolCaller
from src.memory.long_term import LongTermMemory
from src.memory.short_term import ShortTermMemory
from src.memory.structured import StructuredMemory
from src.memory.obsidian.obsidian_store import ObsidianStore
from src.orchestrator.tool_caller import MAX_TOOL_ROUNDS
from src.mega_brain.orchestrator import MegaBrain
from src.agents.registry import AgentRegistry
from src.mcp.manager import MCPManager

router = APIRouter(prefix="/chat", tags=["chat"])


class ChatRequest(BaseModel):
    text: str = Field(..., min_length=1)
    model: Optional[str] = Field(None)
    session_id: Optional[str] = Field(None)
    user_name: Optional[str] = Field(None)
    use_mega_brain: bool = Field(True)
    use_tool_calling: bool = Field(True)


class ChatResponse(BaseModel):
    response: str
    model_used: str
    mega_brain: Optional[Dict[str, Any]] = None
    tool_calls: Optional[List[Dict[str, Any]]] = None
    rounds: Optional[int] = None


# Global instances (will be initialized in main.py)
long_term = None
short_term = None
structured = None
obsidian = None
primary_llm = None
sessions_manager = None
mcp_manager = None
planner = None
executor = None
mega_brain = None


def get_primary_llm(model_id: str = None) -> LLM:
    model = model_id or settings.PRIMARY_LLM_MODEL
    from src.core.llm import LLM
    from src.core.config import settings
    return LLM(model=model_id or settings.PRIMARY_LLM_MODEL)


@router.post("/chat")
async def chat(req: ChatRequest, current_user = Depends(get_current_user)):
    """Endpoint de chat principal com autenticação."""
    # Implementation moved to main.py for now
    # This router provides the interface definition
    pass


@router.websocket("/stream")
async def chat_stream(ws, current_user = Depends(get_current_user)):
    """WebSocket streaming chat."""
    pass