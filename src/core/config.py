import os
from dotenv import load_dotenv

load_dotenv()

# ===== LISTAS GLOBAIS DE MODELOS =====
TITULAR_MODELS = [
    "claude-opus-5",
    "claude-sonnet-5",
    "claude-fable-5",
    "claude-opus-4-8",
    "claude-opus-4-7",
    "claude-sonnet-4-6",
    "claude-opus-4-6",
    "claude-opus-4-5-20251101",
    "claude-haiku-4-5-20251001",
    "claude-sonnet-4-5-20250929",
    "nvidia/deepseek-ai/deepseek-v4-pro",
    "nvidia/nvidia/nemotron-3-ultra-550b-a55b",
    "nvidia/deepseek-ai/deepseek-v4-flash",
    "nvidia/z-ai/glm-5.2",
    "nvidia/minimaxai/minimax-m3",
    "gc/gemini-2.5-pro",
    "gc/gemini-2.5-flash",
    "gc/gemini-2.5-flash-lite",
    "gc/gemini-3.1-flash-lite-preview",
]

RESERVA_MODELS = []


class Settings:
    # ===== CHAVES DE API =====
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
    NINEROUTER_API_KEY = os.getenv("NINEROUTER_API_KEY")
    NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY")

    # ===== ENDPOINTS =====
    OPENROUTER_PRIMARY_BASE_URL = os.getenv("OPENROUTER_PRIMARY_BASE_URL", "")       # Anthropic direta
    OPENROUTER_SECONDARY_BASE_URL = os.getenv("OPENROUTER_SECONDARY_BASE_URL", "")   # Túnel 9router
    OPENROUTER_TERTIARY_BASE_URL = os.getenv("OPENROUTER_TERTIARY_BASE_URL", "")     # Localhost 9router

    # ===== MODELOS PADRÃO =====
    PRIMARY_LLM_MODEL = os.getenv("PRIMARY_LLM_MODEL", "claude-opus-5")
    SECONDARY_LLM_MODEL = os.getenv("SECONDARY_LLM_MODEL", "claude-sonnet-5")
    LIGHTWEIGHT_MODEL = os.getenv("LIGHTWEIGHT_MODEL", "claude-haiku-4-5-20251001")

    # ===== LLM SECUNDÁRIO (legado) =====
    SECONDARY_LLM_PROVIDER = "openrouter"
    SECONDARY_LLM_API_KEY = os.getenv("NINEROUTER_API_KEY")
    SECONDARY_LLM_API_BASE = os.getenv("OPENROUTER_PRIMARY_BASE_URL") or os.getenv("OPENROUTER_SECONDARY_BASE_URL")

    # ===== MEMÓRIA =====
    EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
    EMBEDDING_MODE = os.getenv("EMBEDDING_MODE", "offline")
    CHROMA_PERSIST_DIR = os.getenv("CHROMA_PERSIST_DIR", "./chroma_data")
    SQLITE_DB_PATH = os.getenv("SQLITE_DB_PATH", "./orion_memory.db")

    # ===== VOZ (ElevenLabs) =====
    ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY", "")
    ELEVENLABS_VOICE_ID = os.getenv("ELEVENLABS_VOICE_ID", "")

    # ===== STT (Whisper / faster-whisper) =====
    WHISPER_MODEL = os.getenv("WHISPER_MODEL", "base")
    WHISPER_DEVICE = os.getenv("WHISPER_DEVICE", "cpu")
    WHISPER_COMPUTE_TYPE = os.getenv("WHISPER_COMPUTE_TYPE", "int8")

    # ===== OUTROS =====
    OBSIDIAN_VAULT_PATH = os.getenv("OBSIDIAN_VAULT_PATH", "./orion_vault")
    N8N_BASE_URL = os.getenv("N8N_BASE_URL", "http://localhost:5678")
    TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "")
    HF_TOKEN = os.getenv("HF_TOKEN", "")

    # ===== FALLBACKS =====
    @staticmethod
    def _make_fallback(*agent_models):
        combined = []
        seen = set()
        for m in list(agent_models) + TITULAR_MODELS + RESERVA_MODELS:
            if m not in seen:
                seen.add(m)
                combined.append({"model": m})
        return combined

    AGENT_FALLBACKS = {
        "critic": _make_fallback("claude-sonnet-5", "gc/gemini-2.5-flash"),
        "advocate": _make_fallback("claude-sonnet-5", "gc/gemini-2.5-flash"),
        "synthesizer": _make_fallback("claude-opus-5", "nvidia/nvidia/nemotron-3-ultra-550b-a55b"),
        "aios_master": _make_fallback("claude-opus-5", "nvidia/nvidia/nemotron-3-ultra-550b-a55b"),
        "developer": _make_fallback("claude-sonnet-5", "nvidia/deepseek-ai/deepseek-v4-flash"),
        "analyst": _make_fallback("claude-opus-4-8", "gc/gemini-2.5-pro"),
        "lightweight": _make_fallback("claude-haiku-4-5-20251001", "gc/gemini-2.5-flash-lite"),
    }

    # ===== CATÁLOGO PARA /models =====
    AVAILABLE_MODELS = [
        {"id": "claude-opus-5", "name": "Claude Opus 5", "group": "Premium"},
        {"id": "claude-sonnet-5", "name": "Claude Sonnet 5", "group": "Premium"},
        {"id": "claude-fable-5", "name": "Claude Fable 5", "group": "Premium"},
        {"id": "claude-opus-4-8", "name": "Claude Opus 4.8", "group": "Premium"},
        {"id": "claude-opus-4-7", "name": "Claude Opus 4.7", "group": "Premium"},
        {"id": "claude-sonnet-4-6", "name": "Claude Sonnet 4.6", "group": "Premium"},
        {"id": "claude-opus-4-6", "name": "Claude Opus 4.6", "group": "Premium"},
        {"id": "claude-opus-4-5-20251101", "name": "Claude Opus 4.5", "group": "Premium"},
        {"id": "claude-haiku-4-5-20251001", "name": "Claude Haiku 4.5", "group": "Econômico"},
        {"id": "claude-sonnet-4-5-20250929", "name": "Claude Sonnet 4.5", "group": "Premium"},
        {"id": "nvidia/deepseek-ai/deepseek-v4-pro", "name": "DeepSeek V4 Pro", "group": "Premium"},
        {"id": "nvidia/nvidia/nemotron-3-ultra-550b-a55b", "name": "Nemotron 3 Ultra", "group": "Premium"},
        {"id": "nvidia/deepseek-ai/deepseek-v4-flash", "name": "DeepSeek V4 Flash", "group": "Médio"},
        {"id": "nvidia/z-ai/glm-5.2", "name": "GLM 5.2", "group": "Médio"},
        {"id": "nvidia/minimaxai/minimax-m3", "name": "MiniMax M3", "group": "Médio"},
        {"id": "gc/gemini-2.5-pro", "name": "Gemini 2.5 Pro", "group": "Premium"},
        {"id": "gc/gemini-2.5-flash", "name": "Gemini 2.5 Flash", "group": "Médio"},
        {"id": "gc/gemini-2.5-flash-lite", "name": "Gemini 2.5 Flash Lite", "group": "Econômico"},
        {"id": "gc/gemini-3.1-flash-lite-preview", "name": "Gemini 3.1 Flash Lite", "group": "Econômico"},
    ]

    @classmethod
    def get_model_info(cls, model_id: str) -> dict | None:
        for m in cls.AVAILABLE_MODELS:
            if m["id"] == model_id:
                return m
        return None

    @classmethod
    def get_api_key_for_endpoint(cls, endpoint_type: str) -> str:
        """Retorna a chave de API apropriada para o tipo de endpoint."""
        if endpoint_type == "anthropic":
            return cls.ANTHROPIC_API_KEY
        elif endpoint_type in ("openrouter", "local"):
            return cls.NINEROUTER_API_KEY
        return cls.NINEROUTER_API_KEY or cls.ANTHROPIC_API_KEY


settings = Settings()