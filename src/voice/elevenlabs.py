"""Integração com ElevenLabs — Speech-to-Text (STT) e Text-to-Speech (TTS)."""
import os
import asyncio
import httpx
from src.core.config import settings

ELEVENLABS_BASE = "https://api.elevenlabs.io/v1"


class ElevenLabsVoice:
    def __init__(self, api_key: str = None, voice_id: str = None):
        self.api_key = api_key or os.getenv("ELEVENLABS_API_KEY", "")
        self.voice_id = voice_id or os.getenv("ELEVENLABS_VOICE_ID", "")

    async def speech_to_text(self, audio_bytes: bytes) -> str:
        if not self.api_key:
            raise ValueError("ELEVENLABS_API_KEY não configurada.")

        return await asyncio.to_thread(self._stt_sync, audio_bytes)

    def _stt_sync(self, audio_bytes: bytes) -> str:
        import requests

        mime_type = "audio/webm"
        filename = "recording.webm"
        if audio_bytes[:4] == b"RIFF":
            mime_type = "audio/wav"
            filename = "recording.wav"

        files = {"file": (filename, audio_bytes, mime_type)}
        data = {"model_id": "scribe_v1", "language_code": "pt"}
        headers = {"xi-api-key": self.api_key}

        resp = requests.post(
            f"{ELEVENLABS_BASE}/speech-to-text",
            files=files,
            data=data,
            headers=headers,
            timeout=120,
        )
        if resp.status_code != 200:
            raise Exception(f"ElevenLabs STT erro {resp.status_code}: {resp.text}")
        result = resp.json()
        return result.get("text", "").strip()

    async def text_to_speech(self, text: str) -> bytes:
        if not self.api_key:
            raise Exception("ELEVENLABS_API_KEY não configurada.")
        if not self.voice_id:
            raise Exception("ELEVENLABS_VOICE_ID não configurado.")

        headers = {
            "xi-api-key": self.api_key,
            "Content-Type": "application/json",
            "Accept": "audio/mpeg",
        }
        payload = {
            "text": text,
            "model_id": "eleven_multilingual_v2",
            "voice_settings": {
                "stability": 0.5,
                "similarity_boost": 0.8,
            },
        }

        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.post(
                f"{ELEVENLABS_BASE}/text-to-speech/{self.voice_id}",
                json=payload,
                headers=headers,
            )
            if resp.status_code != 200:
                raise Exception(f"ElevenLabs TTS erro {resp.status_code}: {resp.text}")
            return resp.content