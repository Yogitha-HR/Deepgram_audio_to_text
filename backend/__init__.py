"""
Backend package exposing Controller, Service, Models, and Config layers.
"""

from .config.settings import (
    get_api_key,
    SUPPORTED_AUDIO_FORMATS,
    DEFAULT_MODEL,
    FALLBACK_MODEL,
    DEEPGRAM_API_URL,
    MIN_FILE_SIZE_BYTES,
)
from .models.schema import SpeakerSegment, TranscriptionResult
from .services.deepgram_service import DeepgramService, DeepgramServiceError
from .controllers.transcription_controller import (
    TranscriptionController,
    AudioValidationError,
)

# Convenience helper matching previous interface
def transcribe_audio_deepgram(file_path: str, api_key: str = None, model: str = DEFAULT_MODEL, diarize: bool = True):
    result = TranscriptionController.transcribe_file(
        file_path=file_path,
        api_key=api_key,
        model=model,
        diarize=diarize
    )
    return result.to_dict()

__all__ = [
    "transcribe_audio_deepgram",
    "TranscriptionController",
    "AudioValidationError",
    "DeepgramService",
    "DeepgramServiceError",
    "TranscriptionResult",
    "SpeakerSegment",
    "get_api_key",
    "SUPPORTED_AUDIO_FORMATS",
    "DEFAULT_MODEL",
    "FALLBACK_MODEL",
]
