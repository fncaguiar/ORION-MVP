#!/usr/bin/env python3
"""Orion MVP – com skills dinâmicas, Mega Brain, AIOS Master e memória."""
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import sys as _sys
if hasattr(_sys.stdout, "reconfigure"):
    _sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    _sys.stderr.reconfigure(encoding="utf-8", errors="replace")

import traceback
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request, Form, File, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Dict, Any

from src.core.llm import LLM
from src.core.config import settings
from src.orchestrator.planner import Planner
from src.orchestrator.executor import Executor
from src.memory.long_term import LongTermMemory
from src.memory.short_term import ShortTermMemory
from src.memory.structured import StructuredMemory
from src.memory.obsidian.obsidian_store import ObsidianStore
from src.agents.registry import AgentRegistry
from src.mega_brain.orchestrator import MegaBrain
from src.aios.master import AIOSMaster
from src.aios.squad_creator import SquadCreator
from src.skills import skills_loader
from src.voice.whisper_stt import WhisperSTT
from src.voice.tts_pipeline import TTSPipeline

tts_pipeline = TTSPipeline()
from src.sessions import SessionManager
from src.mcp.manager import MCPManager
from src.orchestrator.tool_caller import ToolCaller

import uuid
import json
from datetime import datetime

import src.agents.web_searcher
import src.agents.calendar_agent
import src.agents.orion_assistant
import src.agents.research_agent
import src.agents.task_agent
import src.agents.second_brain
import src.agents.architect
import src.agents.developer
import src.agents.ux_designer
import src.agents.qa_tester
import src.agents.project_manager
import src.agents.product_owner
import src.agents.scrum_master
import src.agents.analyst
import src.agents.devops
import src.agents.data_engineer
import src.agents.orion_soul
import src.agents.rootcause


@asynccontextmanager
async def lifespan(app: FastAPI):
    remote_config = PROJECT_ROOT / "src" / "agents" / "remote_agents.json"
    AgentRegistry.load_remote_agents(str(remote_config))
    print(f"Agentes carregados: {AgentRegistry.list_agents()}")
    await structured.init_db()
    await sessions_manager.init_db()

    # Pre-carrega modelo Whisper para evitar latência na primeira requisição
    try:
        print("Carregando modelo Whisper...")
        whisper_stt._load_model()
        print("Modelo Whisper carregado.")
    except Exception as e:
        print(f"Aviso: Erro ao carregar Whisper: {e}")

    try:
        results = await mcp_manager.connect_all()
        for server_name, agents in results.items():
            for agent in agents:
                AgentRegistry._agents[agent.config.name] = agent
            print(f"MCP server '{server_name}' conectado: {len(agents)} tools registradas")
    except Exception as e:
        print(f"Aviso: MCP servers nao conectados: {e}")

    yield

    await mcp_manager.disconnect_all()


app = FastAPI(title="Orion MVP", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

long_term = LongTermMemory()
short_term = ShortTermMemory(max_turns=5)
structured = StructuredMemory()
obsidian = ObsidianStore()

primary_llm = LLM(model=settings.PRIMARY_LLM_MODEL)
sessions_manager = SessionManager()
mcp_manager = MCPManager()

planner = None
executor = Executor()
mega_brain = MegaBrain()
aios_master = AIOSMaster()
squad_creator = SquadCreator()


def get_primary_llm(model_id: str = None) -> LLM:
    model = model_id or settings.PRIMARY_LLM_MODEL
    return LLM(model=model)


class ChatRequest(BaseModel):
    text: str = Field(..., min_length=1)
    model: Optional[str] = Field(None)
    session_id: Optional[str] = Field(None)
    user_name: Optional[str] = Field(None)
    use_mega_brain: bool = Field(True)
    use_tool_calling: bool = Field(True)

    @field_validator('model', mode='before')
    @classmethod
    def ignore_placeholder(cls, v):
        if v is None or v == "" or v == "string":
            return None
        return v


class RememberRequest(BaseModel):
    category: str
    key: str
    value: str


class ProjectRequest(BaseModel):
    text: str
    skills: Optional[List[str]] = []


class ChatResponse(BaseModel):
    response: str
    model_used: str
    mega_brain: Optional[Dict[str, Any]] = None
    tool_calls: Optional[List[Dict[str, Any]]] = None
    rounds: Optional[int] = None


class RememberResponse(BaseModel):
    status: str


class FactsResponse(BaseModel):
    facts: List[dict]


class ModelsResponse(BaseModel):
    models: Dict[str, List[dict]]


class AgentsResponse(BaseModel):
    agents: list


class ProjectResponse(BaseModel):
    project: str
    squad: list
    tasks_results: list
    summary: str


class SkillsReloadResponse(BaseModel):
    status: str
    count: int


class SessionResponse(BaseModel):
    id: str
    title: str
    created_at: str
    message_count: int


class SessionListResponse(BaseModel):
    sessions: List[SessionResponse]


class HistoryResponse(BaseModel):
    session_id: str
    messages: List[dict]


class CreateSessionRequest(BaseModel):
    title: Optional[str] = "Nova conversa"


@app.get("/models", response_model=ModelsResponse)
async def list_models():
    groups = {}
    for m in settings.AVAILABLE_MODELS:
        group = m["group"]
        groups.setdefault(group, []).append({"id": m["id"], "name": m["name"]})
    return {"models": groups}


@app.get("/agents", response_model=AgentsResponse)
async def list_agents():
    return {"agents": AgentRegistry.list_agents()}


@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    global planner
    try:
        primary = get_primary_llm(req.model)

        long_context = await long_term.retrieve_context(req.text, k=3)
        short_context = short_term.get_context()
        facts = await structured.get_all_facts()
        obsidian_facts = obsidian.read_facts()
        all_facts = facts + obsidian_facts
        facts_str = "\n".join([f"- {f['category']}/{f['key']}: {f['value']}" for f in all_facts])
        full_context = (
            f"📌 FATOS PESSOAIS DO USUÁRIO:\n{facts_str}\n\n"
            f"💬 CONVERSA RECENTE:\n{short_context}\n\n"
            f"🧠 MEMÓRIAS RELACIONADAS:\n{long_context}"
        )

        tool_calls_log = None
        tool_rounds = None

        if req.use_tool_calling:
            try:
                caller = ToolCaller(primary, mcp_manager)
                system_prompt = (
                    f"Você é ORION, assistente pessoal do usuário {req.user_name or 'User'}.\n"
                    f"Use as ferramentas disponíveis quando necessário: busque na web, "
                    f"consulte memória, salve fatos, leia arquivos, etc.\n"
                    f"FATOS PESSOAIS:\n{facts_str}\n"
                    f"Responda sempre em português, de forma amigável e útil."
                )
                result = await caller.run(
                    user_input=req.text,
                    system_prompt=system_prompt,
                    context=full_context,
                    user_name=req.user_name or "User",
                )
                reply = result["response"]
                tool_calls_log = result.get("tool_calls", [])
                tool_rounds = result.get("rounds", 0)
            except Exception as e:
                print(f"ToolCaller falhou, usando fluxo tradicional: {e}")
                reply = None
                tool_calls_log = []
                tool_rounds = None
        else:
            reply = None
            tool_calls_log = []
            tool_rounds = None

        if reply is None:
            if planner is None or planner.llm.model != primary.model:
                planner = Planner(primary)

            plan = await planner.generate_plan(req.text, full_context)
            results = await executor.execute_plan(plan)

            debate_result = {}
            if req.use_mega_brain:
                debate_result = await mega_brain.debate(req.text, plan.model_dump(), full_context)

            reply_prompt = (
                f"INSTRUÇÃO: Você é um assistente pessoal. Use os FATOS PESSOAIS abaixo "
                f"para responder à pergunta do usuário.\n\n"
                f"{full_context}\n\n"
                f"PERGUNTA DO USUÁRIO: {req.text}\n\n"
                f"RESULTADOS DOS AGENTES: {results}\n\n"
            )
            if debate_result:
                reply_prompt += (
                    f"DEBATE DO MEGA BRAIN:\n"
                    f"Crítico: {debate_result.get('critic_view', '')}\n"
                    f"Advogado: {debate_result.get('advocate_view', '')}\n"
                    f"Síntese: {debate_result.get('synthesis', '')}\n\n"
                )
            reply_prompt += "RESPOSTA FINAL (em português, amigável e usando os fatos):"
            reply = await primary.complete(reply_prompt)
        else:
            debate_result = {}

        short_term.add_user(req.text)
        short_term.add_assistant(reply)
        await long_term.store_interaction(req.text, reply)
        obsidian.save_conversation(req.text, reply)

        session_id = req.session_id
        if not session_id and req.user_name:
            session_id = await sessions_manager.create_session(req.user_name)
        if session_id:
            await sessions_manager.add_message(session_id, "user", req.text)
            await sessions_manager.add_message(
                session_id, "assistant", reply,
                model=primary.model,
                mega_brain=debate_result if debate_result else None,
            )

        return ChatResponse(
            response=reply,
            model_used=primary.model,
            mega_brain=debate_result if debate_result else None,
            tool_calls=tool_calls_log if tool_calls_log else None,
            rounds=tool_rounds,
        )
    except Exception as e:
        print("\n" + "=" * 60)
        print("🔥 ERRO NO CHAT:")
        traceback.print_exc()
        print("=" * 60 + "\n")
        raise HTTPException(status_code=500, detail=str(e))


@app.websocket("/chat/stream")
async def chat_stream(ws: WebSocket):
    await ws.accept()
    try:
        data = await ws.receive_json()
        text = data.get("text", "")
        model = data.get("model")
        user_name = data.get("user_name", "User")
        use_mega_brain = data.get("use_mega_brain", True)
        use_tool_calling = data.get("use_tool_calling", True)

        primary = get_primary_llm(model)

        long_context = await long_term.retrieve_context(text, k=3)
        short_context = short_term.get_context()
        facts = await structured.get_all_facts()
        obsidian_facts = obsidian.read_facts()
        all_facts = facts + obsidian_facts
        facts_str = "\n".join([f"- {f['category']}/{f['key']}: {f['value']}" for f in all_facts])
        full_context = (
            f"📌 FATOS PESSOAIS DO USUÁRIO:\n{facts_str}\n\n"
            f"💬 CONVERSA RECENTE:\n{short_context}\n\n"
            f"🧠 MEMÓRIAS RELACIONADAS:\n{long_context}"
        )

        system_prompt = (
            f"Você é ORION, assistente pessoal do usuário {user_name}.\n"
            f"FATOS PESSOAIS:\n{facts_str}\n"
            f"Responda sempre em português, de forma amigável e útil."
        )
        user_prompt = f"{full_context}\n\nPERGUNTA DO USUÁRIO: {text}"

        buffer = ""
        async for chunk in primary.stream_complete(user_prompt):
            buffer += chunk
            await ws.send_json({"type": "delta", "content": chunk})

        short_term.add_user(text)
        short_term.add_assistant(buffer)
        await long_term.store_interaction(text, buffer)
        obsidian.save_conversation(text, buffer)

        await ws.send_json({"type": "done", "content": buffer, "model_used": primary.model})
    except WebSocketDisconnect:
        pass
    except Exception as e:
        traceback.print_exc()
        await ws.send_json({"type": "error", "message": str(e)})
        await ws.send_json({"type": "error", "message": str(e)})


@app.post("/remember", response_model=RememberResponse)
async def remember_fact(req: RememberRequest):
    await structured.save_fact(req.category, req.key, req.value)
    obsidian.save_fact(req.category, req.key, req.value)
    return {"status": "ok"}


@app.get("/facts", response_model=FactsResponse)
async def list_facts():
    facts = await structured.get_all_facts()
    return {"facts": facts}


# ========== SESSIONS ==========

@app.get("/sessions", response_model=SessionListResponse)
async def list_sessions(user_name: str = ""):
    s = await sessions_manager.list_sessions(user_name)
    return {"sessions": s}


@app.post("/sessions", response_model=SessionResponse)
async def create_session(req: CreateSessionRequest, user_name: str = ""):
    sid = await sessions_manager.create_session(user_name, req.title or "Nova conversa")
    return {
        "id": sid,
        "title": req.title or "Nova conversa",
        "created_at": datetime.now().isoformat(),
        "message_count": 0,
    }


@app.get("/sessions/{session_id}/history", response_model=HistoryResponse)
async def session_history(session_id: str):
    messages = await sessions_manager.get_history(session_id)
    return {"session_id": session_id, "messages": messages}


@app.delete("/sessions/{session_id}")
async def delete_session(session_id: str):
    await sessions_manager.delete_session(session_id)
    return {"status": "ok"}


class RenameSessionRequest(BaseModel):
    title: str


@app.put("/sessions/{session_id}")
async def rename_session(session_id: str, req: RenameSessionRequest):
    await sessions_manager.update_title(session_id, req.title)
    return {"status": "ok"}


@app.get("/stats")
async def get_stats(user_name: str = ""):
    try:
        stats = await sessions_manager.get_stats(user_name or None)
        fact_count = len(await structured.get_all_facts())
        stats["total_facts"] = fact_count
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/recent")
async def get_recent(user_name: str = "", limit: int = 5):
    try:
        items = await sessions_manager.get_recent(user_name or None, limit)
        return {"interactions": items}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/project", response_model=ProjectResponse)
async def create_project(req: ProjectRequest):
    try:
        if req.skills:
            squad = squad_creator.form_squad(req.skills)
        else:
            squad_info = await squad_creator.create_specialized_squad(req.text)
            squad = squad_info["squad"]

        if not squad:
            raise HTTPException(status_code=404, detail="Nenhum agente adequado encontrado.")

        result = await aios_master.execute_project(req.text, squad)
        return result
    except HTTPException:
        raise
    except Exception as e:
        print("\n" + "=" * 60)
        print("🔥 ERRO NO PROJETO:")
        traceback.print_exc()
        print("=" * 60 + "\n")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/skills/reload", response_model=SkillsReloadResponse)
async def reload_skills():
    skills_loader.reload()
    return {"status": "ok", "count": len(skills_loader.skills)}


@app.get("/mcp/servers")
async def list_mcp_servers():
    return {
        "servers": mcp_manager.connected_servers,
        "total_tools": mcp_manager.total_tools,
        "tools": mcp_manager.get_all_tools(),
    }


@app.get("/mcp/agents")
async def list_mcp_agents():
    return {
        "agents": mcp_manager.list_agents(),
        "total": len(mcp_manager.list_agents()),
    }


@app.get("/chat/tools")
async def list_chat_tools():
    caller = ToolCaller(get_primary_llm(), mcp_manager)
    tools = caller.get_available_tools()
    return {
        "tools": tools,
        "total": len(tools),
        "note": "Estas são as tools disponíveis para o ToolCaller no endpoint /chat",
    }


@app.post("/agent/orion")
async def run_orion_agent(req: ChatRequest):
    agent_cls = AgentRegistry.get_agent("orion_assistant")
    if agent_cls is None:
        raise HTTPException(status_code=404, detail="Agente orion_assistant não encontrado")

    primary = get_primary_llm(req.model)
    agent = agent_cls() if isinstance(agent_cls, type) else agent_cls
    if hasattr(agent, 'inject_llm'):
        agent.inject_llm(primary)
    if hasattr(agent, 'inject_memory'):
        agent.inject_memory(long_term, short_term, structured)
    if hasattr(agent, 'inject_mcp'):
        agent.inject_mcp(mcp_manager)

    result = await agent.execute({
        "text": req.text,
        "user_name": req.user_name or "User",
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


@app.post("/agent/research")
async def run_research_agent(req: ChatRequest):
    primary = get_primary_llm(req.model)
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


@app.post("/agent/task")
async def run_task_agent(req: ChatRequest):
    primary = get_primary_llm(req.model)
    agent_cls = AgentRegistry.get_agent("task_agent")
    if agent_cls is None:
        raise HTTPException(status_code=404, detail="Agente task_agent nao encontrado")
    agent = agent_cls() if isinstance(agent_cls, type) else agent_cls
    agent.llm = primary
    result = await agent.execute({
        "task": req.text,
        "context": req.user_name or "User",
    })
    return result


@app.post("/agent/{agent_name}")
async def run_any_agent(agent_name: str, req: ChatRequest):
    primary = get_primary_llm(req.model)
    agent_cls = AgentRegistry.get_agent(agent_name)
    if agent_cls is None:
        available = AgentRegistry.list_agents()
        raise HTTPException(status_code=404, detail=f"Agente '{agent_name}' nao encontrado. Disponiveis: {available}")
    if agent_name == "second_brain":
        agent = agent_cls(obsidian_store=obsidian)
    elif isinstance(agent_cls, type):
        agent = agent_cls()
    else:
        agent = agent_cls
    if hasattr(agent, 'llm') and agent.llm is None:
        agent.llm = primary
    if hasattr(agent, 'inject_llm'):
        agent.inject_llm(primary)
    if hasattr(agent, 'inject_memory'):
        agent.inject_memory(long_term, short_term, structured)
    if hasattr(agent, 'inject_mcp'):
        agent.inject_mcp(mcp_manager)
    if hasattr(agent, 'store') and agent.store is None:
        agent.store = obsidian
    result = await agent.execute({"text": req.text, "user_name": req.user_name or "User",
                                   **req.model_dump()})
    return {"agent": agent_name, "result": result, "model": primary.model}


# ========== VOICE (STT: Whisper | TTS: edge-tts) ==========

class SpeechToTextResponse(BaseModel):
    text: str


class TextToSpeechRequest(BaseModel):
    text: str


whisper_stt = WhisperSTT()


@app.post("/voice/speech-to-text", response_model=SpeechToTextResponse)
async def speech_to_text(
    audio: UploadFile = File(...),
):
    try:
        audio_bytes = await audio.read()
        text = await whisper_stt.speech_to_text(audio_bytes)
        return {"text": text}
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/voice/text-to-speech")
async def text_to_speech(req: TextToSpeechRequest):
    try:
        audio_bytes = await tts_pipeline.text_to_speech(req.text)
        return Response(content=audio_bytes, media_type="audio/mpeg")
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.websocket("/voice/stream")
async def voice_stream(ws: WebSocket):
    """WebSocket TTS Streaming: recebe texto, envia chunks de áudio binário."""
    await ws.accept()
    try:
        while True:
            data = await ws.receive_json()
            text = data.get("text", "").strip()
            if not text:
                await ws.send_json({"type": "error", "message": "Texto vazio"})
                continue

            voice_name = data.get("voice")  # opcional: pt-BR-AntonioNeural, pt_BR-faber-medium, etc.
            use_piper = data.get("use_piper", False)

            try:
                if use_piper and tts_pipeline.piper:
                    # Piper TTS (WAV chunks)
                    async for chunk in tts_pipeline.piper.text_to_speech_stream(text):
                        await ws.send_bytes(chunk)
                else:
                    # edge-tts (MP3 chunks)
                    async for chunk in tts_pipeline.edge.text_to_speech_stream(text):
                        await ws.send_bytes(chunk)

                await ws.send_json({"type": "done"})
            except Exception as e:
                await ws.send_json({"type": "error", "message": str(e)})

    except WebSocketDisconnect:
        pass
    except Exception as e:
        traceback.print_exc()
        try:
            await ws.send_json({"type": "error", "message": str(e)})
        except:
            pass


# ========== VOICE STT STREAMING ==========

@app.websocket("/voice/stream-stt")
async def voice_stream_stt(ws: WebSocket):
    """WebSocket STT Streaming: recebe chunks de áudio, retorna transcrição incremental."""
    await ws.accept()
    try:
        print("STT WebSocket connected")
        # Parâmetros opcionais na primeira mensagem
        config = await ws.receive_json()
        print(f"STT config: {config}")
        sample_rate = config.get("sample_rate", 48000)
        chunk_duration_ms = config.get("chunk_duration_ms", 30)
        silence_threshold_ms = config.get("silence_threshold_ms", 800)
        language = config.get("language", "pt")
        
        # Atualiza idioma do modelo se necessário
        if language != whisper_stt.language:
            whisper_stt.language = language
        
        async def audio_generator():
            while True:
                msg = await ws.receive()
                print(f"WS msg type: {msg.get('type')}, has_bytes: {'bytes' in msg}, has_text: {'text' in msg}")
                if msg.get("type") == "websocket.disconnect":
                    print("Client disconnected")
                    break
                if msg.get("bytes"):
                    yield msg["bytes"]
                elif msg.get("text"):
                    data = json.loads(msg["text"])
                    if data.get("type") == "end":
                        print("Received end signal")
                        break
        
        print("Starting transcribe_stream")
        try:
            async for result in whisper_stt.transcribe_stream(
                audio_generator(),
                sample_rate=sample_rate,
                chunk_duration_ms=chunk_duration_ms,
                silence_threshold_ms=silence_threshold_ms,
            ):
                print(f"STT result: {result}")
                await ws.send_json(result)
        except Exception as e:
            print(f"transcribe_stream error: {e}")
            traceback.print_exc()
            await ws.send_json({"type": "error", "message": str(e)})
            
    except WebSocketDisconnect:
        print("WebSocket disconnected")
    except Exception as e:
        traceback.print_exc()
        try:
            await ws.send_json({"type": "error", "message": str(e)})
        except:
            pass


# ========== WEB FETCH (scraping de URLs) ==========

class WebFetchRequest(BaseModel):
    url: str

class WebFetchResponse(BaseModel):
    url: str
    title: str
    text: str
    summary: str = ""

@app.post("/web-fetch", response_model=WebFetchResponse)
async def web_fetch(req: WebFetchRequest):
    import httpx as _httpx
    from bs4 import BeautifulSoup
    try:
        async with _httpx.AsyncClient(timeout=30, follow_redirects=True) as client:
            resp = await client.get(req.url, headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            })
            soup = BeautifulSoup(resp.text, "html.parser")
            for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
                tag.decompose()
            title = soup.title.string.strip() if soup.title else req.url
            text = soup.get_text(separator="\n", strip=True)
            text = "\n".join(line.strip() for line in text.splitlines() if line.strip())
            text = text[:50000]
            summary = text[:2000]
            return {"url": req.url, "title": title, "text": text, "summary": summary}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Fetch error: {str(e)}")


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    print("\n" + "=" * 60)
    print("ERRO NA REQUISIÇÃO:")
    traceback.print_exc()
    print("=" * 60 + "\n")
    return JSONResponse(
        status_code=500,
        content={"detail": str(exc), "type": type(exc).__name__},
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

@app.get("/health")
async def health_check():
    """Health check endpoint for Tauri sidecar monitoring"""
    return {
        "status": "healthy",
        "service": "orion-backend",
        "version": "1.0.0",
        "whisper_model": "models/whisper-base",
        "tts": "edge-tts + piper fallback",
        "agents": len(AgentRegistry.list_agents()),
        "mcp_servers": list(mcp_manager._clients.keys()) if hasattr(mcp_manager, '_clients') else []
    }