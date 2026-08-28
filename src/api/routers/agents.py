"""Router de agentes."""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

from src.core.auth import get_current_user, User
from src.core.llm import LLM, get_primary_llm
from src.agents.registry import AgentRegistry
from src.mega_brain.orchestrator import MegaBrain
from src.aios.master import AIOSMaster
from src.aios.squad_creator import SquadCreator
from src.orchestrator.tool_caller import ToolCaller

router = APIRouter(prefix="/agent", tags=["agents"])


class ChatRequest(BaseModel):
    text: str = Field(..., min_length=1)
    model: Optional[str] = None
    use_mega_brain: bool = False
    use_tool_calling: bool = True


@router.post("/orion")
async def run_orion_agent(req: ChatRequest, current_user=Depends(get_current_user)):
    from src.core.llm import get_primary_llm
    from src.agents.registry import AgentRegistry
    from src.mcp.manager import MCPManager
    from src.memory.long_term import LongTermMemory
    from src.memory.short_term import ShortTermMemory
    from src.memory.structured import StructuredMemory
    from src.mcp.manager import MCPManager
    from src.orchestrator.tool_caller import ToolCaller
    
    primary = get_primary_llm(None)
    agent_cls = AgentRegistry.get_agent("orion_assistant")
    if agent_cls is None:
        raise HTTPException(status_code=404, detail="Agente orion_assistant não encontrado")
    
    primary = get_primary_llm(None)
    agent = agent_cls() if isinstance(agent_cls, type) else agent_cls
    if hasattr(agent, 'inject_llm'):
        agent.inject_llm(primary)
    if hasattr(agent, 'inject_memory'):
        from src.memory.long_term import LongTermMemory
        from src.memory.short_term import ShortTermMemory
        from src.memory.structured import StructuredMemory
        agent.inject_memory(None, None, None)
    if hasattr(agent, 'inject_mcp'):
        from src.mcp.manager import MCPManager
        agent.inject_mcp(None)
    
    result = await agent.execute({
        "text": req.text,
        "user_name": "User",
        "use_mega_brain": req.use_mega_brain,
    })
    
    return {
        "response": result.get("response", ""),
        "model_used": primary.model,
        "tool_calls": result.get("tool_calls", []),
        "rounds": result.get("rounds", 0),
        "context_used": result.get("context_used", False),
        "mega_brain": result.get("mega_brain"),
    }


@router.post("/research")
async def run_research_agent(req: ChatRequest, current_user = Depends(get_current_user)):
    primary = get_primary_llm(None)
    agent_cls = AgentRegistry.get_agent("research_agent")
    if agent_cls is None:
        raise HTTPException(status_code=404, detail="Agente research_agent nao encontrado")
    agent = agent_cls() if isinstance(agent_cls, type) else agent_cls
    agent.llm = primary
    result = await agent.execute({
        "topic": req.text,
        "depth": 3,
    })
    return result


@router.post("/task")
async def run_task_agent(req: ChatRequest, current_user = Depends(get_current_user)):
    primary = get_primary_llm(None)
    agent_cls = AgentRegistry.get_agent("task_agent")
    if agent_cls is None:
        raise HTTPException(status_code=404, detail="Agente task_agent nao encontrado")
    agent = agent_cls() if isinstance(agent_cls, type) else agent_cls
    agent.llm = primary
    result = await agent.execute({
        "task": req.text,
        "context": "User",
    })
    return result


@router.post("/{agent_name}")
async def run_any_agent(agent_name: str, req: ChatRequest, current_user = Depends(get_current_user)):
    primary = get_primary_llm(None)
    from src.agents.registry import AgentRegistry
    agent_cls = AgentRegistry.get_agent(agent_name)
    if agent_cls is None:
        available = AgentRegistry.list_agents()
        raise HTTPException(status_code=404, detail=f"Agente '{agent_name}' nao encontrado. Disponiveis: {available}")
    
    if agent_name == "second_brain":
        agent = agent_cls()
    elif isinstance(agent_cls, type):
        agent = agent_cls()
    else:
        agent = agent_cls
    
    if hasattr(agent, 'llm') and agent.llm is None:
        agent.llm = primary
    if hasattr(agent, 'inject_llm'):
        agent.inject_llm(primary)
    if hasattr(agent, 'inject_memory'):
        agent.inject_memory(None, None, None)
    if hasattr(agent, 'inject_mcp'):
        agent.inject_mcp(None)
    if hasattr(agent, 'store') and agent.store is None:
        agent.store = None
    
    result = await agent.execute({"text": req.text, "user_name": "User"})
    return {"agent": agent_name, "result": result, "model": primary.model}