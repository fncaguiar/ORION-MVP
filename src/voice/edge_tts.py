import io
import tempfile
import os

try:
    import edge_tts as _edge_tts
    EDGE_TTS_AVAILABLE = True
except ImportError:
    _edge_tts = None
    EDGE_TTS_AVAILABLE = False


class EdgeTTS:
    """Wrapper for edge-tts with fallback to ElevenLabs."""

    def __init__(self, voice: str = "pt-BR-AntonioNeural"):
        self.voice = voice

    async def text_to_speech(self, text: str) -> bytes:
        if not EDGE_TTS_AVAILABLE:
            raise Exception("edge-tts not installed. Run: pip install edge-tts")
        try:
            mp3_data = io.BytesIO()
            communicate = _edge_tts.Communicate(text, self.voice)
            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    mp3_data.write(chunk["data"])
            return mp3_data.getvalue()
        except Exception as e:
            raise Exception(f"edge-tts error: {e}")