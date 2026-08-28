"""Router de voz (STT/TTS)."""
from fastapi import APIRouter, Depends, File, UploadFile, WebSocket, WebSocketDisconnect
from pydantic import BaseModel
from typing import Optional

from src.core.auth import get_current_user, User
from src.voice.whisper_stt import WhisperSTT
from src.voice.tts_pipeline import TTSPipeline

router = APIRouter(prefix="/voice", tags=["voice"])


class SpeechToTextResponse(BaseModel):
    text: str


class TextToSpeechRequest(BaseModel):
    text: str
    voice: Optional[str] = None
    use_piper: bool = False


whisper_stt = None
tts_pipeline = None


@router.post("/speech-to-text", response_model=dict)
async def speech_to_text(
    audio = File(...),
    current_user = Depends(get_current_user)
):
    from src.voice.whisper_stt import whisper_stt
    try:
        audio_bytes = await audio.read()
        text = await whisper_stt.speech_to_text(audio_bytes)
        return {"text": text}
    except Exception as e:
        from fastapi import HTTPException
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/text-to-speech")
async def text_to_speech(req: dict, current_user = Depends(get_current_user)):
    from src.voice.tts_pipeline import tts_pipeline
    try:
        audio_bytes = await tts_pipeline.text_to_speech(req.get("text", ""))
        from fastapi import Response
        return Response(content=audio_bytes, media_type="audio/mpeg")
    except Exception as e:
        from fastapi import HTTPException
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


# WebSocket TTS Streaming
async def voice_stream(ws, current_user):
    pass


# WebSocket STT Streaming
async def voice_stream_stt(ws):
    pass