"""STT com faster-whisper (modelos openai/whisper) — local, gratuito e privado."""
import asyncio
import os
import tempfile
import struct
from typing import AsyncGenerator, Optional

from src.core.config import settings

try:
    from faster_whisper import WhisperModel
    FASTER_WHISPER_AVAILABLE = True
except ImportError:
    WhisperModel = None
    FASTER_WHISPER_AVAILABLE = False

# VAD baseado em energia (sem dependências externas)
VAD_AVAILABLE = True


class WhisperSTT:
    def __init__(self, model: str = None, device: str = None,
                 compute_type: str = None, language: str = "pt"):
        self.model_name = model or settings.WHISPER_MODEL
        self.device = device or settings.WHISPER_DEVICE
        self.compute_type = compute_type or settings.WHISPER_COMPUTE_TYPE
        self.language = language
        self._model = None

    def _load_model(self):
        if self._model is None:
            if not FASTER_WHISPER_AVAILABLE:
                raise Exception("faster-whisper nao instalado. Rode: pip install faster-whisper")
            print(f"Carregando modelo Whisper '{self.model_name}' ({self.device}/{self.compute_type})...")
            self._model = WhisperModel(
                self.model_name,
                device=self.device,
                compute_type=self.compute_type,
            )
        return self._model

    def _transcribe_sync(self, audio_bytes: bytes) -> str:
        model = self._load_model()

        if audio_bytes[:4] == b"\x1aE\xdf\xa3":
            suffix = ".webm"
        elif audio_bytes[:4] == b"RIFF":
            suffix = ".wav"
        else:
            # Raw PCM without header - will create WAV with proper header
            suffix = ".wav"

        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
            # If raw PCM (no header), write WAV header
            if audio_bytes[:4] != b"\x1aE\xdf\xa3" and audio_bytes[:4] != b"RIFF":
                import wave
                with wave.open(tmp, 'wb') as wf:
                    wf.setnchannels(1)
                    wf.setsampwidth(2)
                    wf.setframerate(16000)
                    wf.writeframes(audio_bytes)
            else:
                tmp.write(audio_bytes)
            path = tmp.name

        try:
            segments, _info = model.transcribe(
                path,
                language=self.language,
                beam_size=5,
                vad_filter=True,
            )
            parts = [seg.text.strip() for seg in segments]
            return " ".join(parts).strip()
        finally:
            try:
                os.unlink(path)
            except OSError:
                pass

    async def speech_to_text(self, audio_bytes: bytes) -> str:
        return await asyncio.to_thread(self._transcribe_sync, audio_bytes)

    async def transcribe_stream(
        self,
        audio_chunks: AsyncGenerator[bytes, None],
        sample_rate: int = 48000,
        chunk_duration_ms: int = 30,
        silence_threshold_ms: int = 800,
    ) -> AsyncGenerator[dict, None]:
        """
        Transcrição incremental em tempo real via WebSocket (VAD baseado em energia).
        
        Args:
            audio_chunks: Async generator de chunks de áudio (bytes, webm/opus ou PCM)
            sample_rate: Taxa de amostragem esperada (default 48kHz do navegador)
            chunk_duration_ms: Duração de cada chunk para VAD (10, 20, 30ms)
            silence_threshold_ms: Silêncio para considerar fim de fala (ms)
        
        Yields:
            dict: {"type": "interim|final", "text": "...", "is_final": bool}
        """
        if not VAD_AVAILABLE:
            raise Exception("VAD não disponível")
        
        print("[DEBUG] transcribe_stream started")
        import sys
        sys.stdout.flush()
        
        model = self._load_model()

        # VAD baseado em energia (RMS) - sem dependências externas
        target_sr = 16000
        frame_size = int(target_sr * chunk_duration_ms / 1000)  # samples per frame
        frame_bytes = frame_size * 2  # 16-bit = 2 bytes per sample

        # Threshold de energia para considerar fala (ajustável)
        ENERGY_THRESHOLD = 0.01  # RMS normalizado
        silence_frames = 0
        max_silence_frames = silence_threshold_ms // chunk_duration_ms
        speech_started = False
        segment_buffer = bytearray()

        async def transcribe_segment(audio_data: bytes) -> str:
            """Transcreve um segmento de áudio completo."""
            if len(audio_data) < 1000:  # muito curto
                return ""
            
            # Detecta formato do áudio acumulado
            is_webm = audio_data[:4] == b"\x1aE\xdf\xa3"
            is_wav = audio_data[:4] == b"RIFF"
            
            print(f"[DEBUG] transcribe_segment: len={len(audio_data)}, first4={audio_data[:4].hex()}, is_webm={is_webm}, is_wav={is_wav}")
            
            # Cria arquivo temporário com extensão correta
            if not is_webm and not is_wav:
                # PCM bruto -> cria WAV com header válido
                suffix = ".wav"
            elif is_wav:
                suffix = ".wav"
            else:
                suffix = ".webm"
            
            with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
                path = tmp.name
            
            try:
                # Escreve o arquivo com formato correto
                if not is_webm and not is_wav:
                    # PCM bruto -> cria WAV com header RIFF válido
                    import wave
                    with wave.open(path, 'wb') as wf:
                        wf.setnchannels(1)
                        wf.setsampwidth(2)
                        wf.setframerate(16000)
                        wf.writeframes(audio_data)
                elif is_wav:
                    # Já tem header WAV, escreve direto
                    with open(path, 'wb') as f:
                        f.write(audio_data)
                else:
                    # webm/opus
                    with open(path, 'wb') as f:
                        f.write(audio_data)
                
                segments, _ = model.transcribe(
                    path,
                    language=self.language,
                    beam_size=5,
                    vad_filter=False,
                )
                parts = [seg.text.strip() for seg in segments]
                return " ".join(parts).strip()
            finally:
                try:
                    os.unlink(path)
                except OSError:
                    pass

        def compute_rms(pcm_data: bytes) -> float:
            """Calcula RMS normalizado de frame PCM 16-bit mono."""
            if len(pcm_data) < 2:
                return 0.0
            samples = struct.unpack('<%dh' % (len(pcm_data) // 2), pcm_data)
            if not samples:
                return 0.0
            sum_sq = sum(s * s for s in samples)
            rms = (sum_sq / len(samples)) ** 0.5
            return rms / 32768.0  # normaliza para 0-1

        async for chunk in audio_chunks:
            if not chunk:
                continue

            # Detecta formato
            is_webm = chunk[:4] == b"\x1aE\xdf\xa3"
            is_wav = chunk[:4] == b"RIFF"

            # Para PCM 16kHz mono (assumimos se não webm/wav e tamanho compatível)
            if not is_webm and not is_wav and len(chunk) >= frame_bytes:
                # Processa frame a frame para VAD
                for i in range(0, len(chunk) - frame_bytes + 1, frame_bytes):
                    frame = chunk[i:i+frame_bytes]
                    if len(frame) == frame_bytes:
                        rms = compute_rms(frame)
                        is_speech = rms > ENERGY_THRESHOLD

                        if is_speech:
                            speech_started = True
                            silence_frames = 0
                            segment_buffer.extend(chunk[i:i+frame_bytes])
                        elif speech_started:
                            silence_frames += 1
                            segment_buffer.extend(chunk[i:i+frame_bytes])

                            if silence_frames >= max_silence_frames:
                                # Fim de segmento de fala
                                if segment_buffer:
                                    text = await transcribe_segment(bytes(segment_buffer))
                                    if text:
                                        yield {"type": "final", "text": text, "is_final": True}
                                speech_started = False
                                silence_frames = 0
                                segment_buffer = bytearray()

            # Para WebM/Opus: acumula e usa threshold de tempo
            elif is_webm or is_wav:
                segment_buffer.extend(chunk)
                # Heurística: se buffer grande o suficiente, transcreve interim
                if speech_started and len(segment_buffer) > target_sr * 4:  # ~4s
                    interim_text = await transcribe_segment(bytes(segment_buffer))
                    if interim_text:
                        yield {"type": "interim", "text": interim_text, "is_final": False}
                    segment_buffer = bytearray()  # reset para próxima janela

        # Flush final
        if segment_buffer:
            text = await transcribe_segment(bytes(segment_buffer))
            if text:
                yield {"type": "final", "text": text, "is_final": True}

    async def speech_to_text(self, audio_bytes: bytes) -> str:
        return await asyncio.to_thread(self._transcribe_sync, audio_bytes)