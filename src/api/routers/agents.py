"""Router de agentes."""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

from src.core.auth import get_current_user, User
from src.core.llm import LLM, get_primary_llm
from src.agents.registry import AgentRegistry
from src.agents.base import AgentConfig
from src.mega_brain.orchestrator import MegaBrain
from src.aios.master import AIOSMaster
from src.aios.squad_creator import SquadCreator
from src.orchestrator.tool_caller import ToolCaller

router = APIRouter(prefix="/agent", tags=["agents"])


class AgentInfo(BaseModel):
    """Informações de um agente registrado."""
    name: str
    description: str
    category: str
    color: str
    icon: Optional[str] = None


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


# Mapeamento de categorias e cores para agentes
AGENT_CATEGORIES = {
    "orion_assistant": {"category": "core", "color": "#00c8e8", "icon": "M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5"},
    "orion_soul": {"category": "core", "color": "#a855f7", "icon": "M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z"},
    "second_brain": {"category": "memory", "color": "#00e5a0", "icon": "M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z"},
    "research_agent": {"category": "research", "color": "#06b6d4", "icon": "M15.5 14h-.79l-.28-.27A6.47 6.47 0 0016 9.5 6.5 6.5 0 109.5 16c1.61 0 3.09-.59 4.23-1.57l.27.28v.79l5 4.99L20.49 19l-4.99-5zm-6 0C7.01 14 5 11.99 5 9.5S7.01 5 9.5 5 14 7.01 14 9.5 11.99 14 9.5 14z"},
    "analyst": {"category": "research", "color": "#00e5a0", "icon": "M19 3H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zM9 17H7v-7h2v7zm4 0h-2V7h2v10zm4 0h-2v-4h2v4z"},
    "web_searcher": {"category": "research", "color": "#06b6d4", "icon": "M15.5 14h-.79l-.28-.27A6.47 6.47 0 0016 9.5 6.5 6.5 0 109.5 16c1.61 0 3.09-.59 4.23-1.57l.27.28v.79l5 4.99L20.49 19l-4.99-5zm-6 0C7.01 14 5 11.99 5 9.5S7.01 5 9.5 5 14 7.01 14 9.5 11.99 14 9.5 14z"},
    "developer": {"category": "engineering", "color": "#ffd93d", "icon": "M9.4 16.6L4.8 12l4.6-4.6L8 6l-6 6 6 6 1.4-1.4zm5.2 0l4.6-4.6-4.6-4.6L16 6l6 6-6 6-1.4-1.4z"},
    "architect": {"category": "engineering", "color": "#ffd93d", "icon": "M9.4 16.6L4.8 12l4.6-4.6L8 6l-6 6 6 6 1.4-1.4zm5.2 0l4.6-4.6-4.6-4.6L16 6l6 6-6 6-1.4-1.4z"},
    "data_engineer": {"category": "engineering", "color": "#ffd93d", "icon": "M19 3H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zM9 17H7v-7h2v7zm4 0h-2V7h2v10zm4 0h-2v-4h2v4z"},
    "devops": {"category": "engineering", "color": "#ffd93d", "icon": "M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-1 17.93c-3.95-.49-7-3.85-7-7.93 0-.62.08-1.21.21-1.79L9 15v1c0 1.1.9 2 2 2v1.93zm6.9-2.54c-.26-.81-1-1.39-1.9-1.39h-1v-3c0-.55-.45-1-1-1H8v-2h2c.55 0 1-.45 1-1V7h2c1.1 0 2-.9 2-2v-.41c2.93 1.19 5 4.06 5 7.41 0 2.08-.8 3.97-2.1 5.39z"},
    "qa_tester": {"category": "engineering", "color": "#ff6b6b", "icon": "M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-1 17.93c-3.95-.49-7-3.85-7-7.93 0-.62.08-1.21.21-1.79L9 15v1c0 1.1.9 2 2 2v1.93zm6.9-2.54c-.26-.81-1-1.39-1.9-1.39h-1v-3c0-.55-.45-1-1-1H8v-2h2c.55 0 1-.45 1-1V7h2c1.1 0 2-.9 2-2v-.41c2.93 1.19 5 4.06 5 7.41 0 2.08-.8 3.97-2.1 5.39z"},
    "rootcause": {"category": "engineering", "color": "#ef4444", "icon": "M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-1 17.93c-3.95-.49-7-3.85-7-7.93 0-.62.08-1.21.21-1.79L9 15v1c0 1.1.9 2 2 2v1.93zm6.9-2.54c-.26-.81-1-1.39-1.9-1.39h-1v-3c0-.55-.45-1-1-1H8v-2h2c.55 0 1-.45 1-1V7h2c1.1 0 2-.9 2-2v-.41c2.93 1.19 5 4.06 5 7.41 0 2.08-.8 3.97-2.1 5.39z"},
    "task_agent": {"category": "productivity", "color": "#c084fc", "icon": "M8 5v14l11-7z"},
    "project_manager": {"category": "productivity", "color": "#c084fc", "icon": "M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z"},
    "scrum_master": {"category": "productivity", "color": "#c084fc", "icon": "M17 21v-2a4 4 0 00-4-4H5a4 4 0 00-4 4v2M9 11a4 4 0 100-8 4 4 0 000 8zm14-8a4 4 0 00-3 3.87M16 3.13a4 4 0 010 7.75"},
    "product_owner": {"category": "productivity", "color": "#c084fc", "icon": "M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z"},
    "ux_designer": {"category": "design", "color": "#ec4899", "icon": "M9.4 16.6L4.8 12l4.6-4.6L8 6l-6 6 6 6 1.4-1.4zm5.2 0l4.6-4.6-4.6-4.6L16 6l6 6-6 6-1.4-1.4z"},
    "calendar_agent": {"category": "productivity", "color": "#f59e0b", "icon": "M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"},
}


@router.get("/list", response_model=List[AgentInfo])
async def list_agents(current_user=Depends(get_current_user)):
    """Lista todos os agentes registrados com metadados."""
    agent_names = AgentRegistry.list_agents()
    agents_info = []
    
    for name in agent_names:
        agent_cls = AgentRegistry.get_agent(name)
        if agent_cls:
            # Instanciar temporariamente para pegar config
            try:
                if isinstance(agent_cls, type):
                    temp_agent = agent_cls()
                    config = temp_agent.config
                else:
                    config = agent_cls.config
                
                meta = AGENT_CATEGORIES.get(name, {"category": "other", "color": "#64748b", "icon": "M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2z"})
                agents_info.append(AgentInfo(
                    name=config.name,
                    description=config.description,
                    category=meta["category"],
                    color=meta["color"],
                    icon=meta["icon"]
                ))
            except Exception:
                meta = AGENT_CATEGORIES.get(name, {"category": "other", "color": "#64748b", "icon": "M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2z"})
                agents_info.append(AgentInfo(
                    name=name,
                    description=f"Agente {name}",
                    category=meta["category"],
                    color=meta["color"],
                    icon=meta["icon"]
                ))
    
    return agents_info