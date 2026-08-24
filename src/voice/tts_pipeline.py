"""TTS Pipeline: edge-tts (default) → Piper (fallback offline)."""
import io
import wave
from typing import Optional
from src.core.config import settings

# edge-tts (primário - cloud, gratuito)
try:
    import edge_tts as _edge_tts
    EDGE_TTS_AVAILABLE = True
except ImportError:
    _edge_tts = None
    EDGE_TTS_AVAILABLE = False

# Piper TTS (fallback - offline, ultra-rápido)
try:
    from piper.voice import PiperVoice
    PIPER_AVAILABLE = True
except ImportError:
    PiperVoice = None
    PIPER_AVAILABLE = False


class EdgeTTS:
    """Microsoft Edge TTS (cloud, gratuito, streaming nativo)."""

    def __init__(self, voice: str = "pt-BR-AntonioNeural"):
        self.voice = voice

    async def text_to_speech(self, text: str) -> bytes:
        if not EDGE_TTS_AVAILABLE:
            raise Exception("edge-tts não instalado. Rode: pip install edge-tts")
        mp3_data = io.BytesIO()
        communicate = _edge_tts.Communicate(text, self.voice)
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                mp3_data.write(chunk["data"])
        return mp3_data.getvalue()

    async def text_to_speech_stream(self, text: str):
        """Gera chunks de áudio para streaming."""
        if not EDGE_TTS_AVAILABLE:
            raise Exception("edge-tts não instalado.")
        communicate = _edge_tts.Communicate(text, self.voice)
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                yield chunk["data"]


class PiperTTS:
    """Piper TTS (offline, ultra-rápido, CPU-only)."""

    def __init__(self, voice_name: str = "pt_BR-faber-medium", download_dir: str = "models/piper"):
        self.voice_name = voice_name
        self.download_dir = download_dir
        self._voice = None

    def _load_voice(self):
        if self._voice is None:
            if not PIPER_AVAILABLE:
                raise Exception("piper-tts não instalado. Rode: pip install piper-tts")
            model_path = f"{self.download_dir}/{self.voice_name}.onnx"
            config_path = f"{self.download_dir}/{self.voice_name}.onnx.json"
            import os
            if not os.path.exists(model_path) or not os.path.exists(config_path):
                raise Exception(f"Voz Piper não encontrada: {model_path}. Baixe os arquivos .onnx e .json para {self.download_dir}/")
            self._voice = PiperVoice.load(model_path, config_path=config_path)
        return self._voice

    def text_to_speech(self, text: str) -> bytes:
        """Síncrono - retorna WAV completo."""
        voice = self._load_voice()
        import io
        wav_buffer = io.BytesIO()
        with wave.open(wav_buffer, "wb") as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)  # 16-bit
            wav_file.setframerate(voice.config.sample_rate)
            for audio_bytes in voice.synthesize(text):
                wav_file.writeframes(audio_bytes)
        return wav_buffer.getvalue()

    async def text_to_speech_stream(self, text: str):
        """Gera chunks WAV para streaming."""
        voice = self._load_voice()
        import io
        import wave
        # Header WAV
        wav_header = io.BytesIO()
        with wave.open(wav_header, "wb") as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(voice.config.sample_rate)
        yield wav_header.getvalue()
        # Audio chunks
        for audio_bytes in voice.synthesize_stream(text):
            yield audio_bytes


class TTSPipeline:
    """Pipeline: edge-tts (default) → Piper (fallback offline)."""

    def __init__(self, edge_voice: str = "pt-BR-AntonioNeural",
                 piper_voice: str = "pt_BR-faber-medium",
                 piper_dir: str = "models/piper"):
        self.edge = EdgeTTS(edge_voice)
        self.piper = PiperTTS(piper_voice) if PIPER_AVAILABLE else None

    async def text_to_speech(self, text: str) -> bytes:
        """Tenta edge-tts; se falhar (sem internet), cai para Piper."""
        try:
            return await self.edge.text_to_speech(text)
        except Exception as e:
            print(f"edge-tts falhou: {e}. Tentando Piper...")
            if self.piper:
                return self.piper.text_to_speech(text)
            raise

    async def text_to_speech_stream(self, text: str):
        """Streaming: tenta edge-tts; fallback para Piper."""
        try:
            async for chunk in self.edge.text_to_speech_stream(text):
                yield chunk
        except Exception as e:
            print(f"edge-tts stream falhou: {e}. Tentando Piper stream...")
            if self.piper:
                async for chunk in self.piper.text_to_speech_stream(text):
                    yield chunk
            else:
                raise