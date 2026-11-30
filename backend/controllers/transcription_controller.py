"""
Transcription controller orchestrating file validation and transcription flow.
"""

import os
from typing import Dict, Any, List
from backend.config.settings import (
    SUPPORTED_AUDIO_FORMATS,
    MIN_FILE_SIZE_BYTES,
    get_api_key,
    DEFAULT_MODEL,
)
from backend.models.schema import TranscriptionResult, SpeakerSegment
from backend.services.deepgram_service import DeepgramService


class AudioValidationError(Exception):
    """Raised when an audio file fails validation safeguards."""
    pass


class TranscriptionController:
    """Controller orchestrating audio validation, service calls, and response parsing."""

    MIME_MAP = {
        ".mp3": "audio/mp3",
        ".wav": "audio/wav",
        ".m4a": "audio/m4a",
        ".ogg": "audio/ogg",
        ".flac": "audio/flac",
        ".aac": "audio/aac",
        ".webm": "audio/webm"
    }

    @classmethod
    def validate_file(cls, file_path: str) -> None:
        """
        Validates file existence, supported extension, and minimum size.
        """
        if not os.path.exists(file_path):
            raise AudioValidationError(f"File not found: '{file_path}'")

        ext = os.path.splitext(file_path)[1].lower()
        if ext not in SUPPORTED_AUDIO_FORMATS:
            raise AudioValidationError(
                f"Unsupported format '{ext}'. Allowed: {', '.join(SUPPORTED_AUDIO_FORMATS)}"
            )

        file_size = os.path.getsize(file_path)
        if file_size < MIN_FILE_SIZE_BYTES:
            raise AudioValidationError(
                f"File too small ({file_size} bytes). Likely empty or corrupted."
            )

    @classmethod
    def get_mime_type(cls, file_path: str) -> str:
        ext = os.path.splitext(file_path)[1].lower()
        return cls.MIME_MAP.get(ext, "audio/*")

    @classmethod
    def transcribe_file(
        cls,
        file_path: str,
        api_key: str = None,
        model: str = DEFAULT_MODEL,
        diarize: bool = True
    ) -> TranscriptionResult:
        """
        Full orchestration: Validates audio, calls Deepgram service, parses into schema.
        """
        cls.validate_file(file_path)

        resolved_key = api_key or get_api_key()
        if not resolved_key:
            raise ValueError("Deepgram API Key is missing. Set it in .env or provide it in sidebar.")

        mime_type = cls.get_mime_type(file_path)

        with open(file_path, "rb") as f:
            audio_data = f.read()

        service = DeepgramService(api_key=resolved_key)
        raw_data = service.transcribe(
            audio_data=audio_data,
            mime_type=mime_type,
            model=model,
            diarize=diarize
        )

        return cls._parse_response(raw_data)

    @staticmethod
    def _parse_response(data: Dict[str, Any]) -> TranscriptionResult:
        """
        Parses Deepgram JSON response into a structured TranscriptionResult domain model.
        """
        results = data.get("results", {})
        channels = results.get("channels", [])

        if not channels or not channels[0].get("alternatives"):
            return TranscriptionResult(transcript="", duration=0.0, confidence=0.0, speaker_segments=[])

        alt = channels[0]["alternatives"][0]
        full_transcript = alt.get("transcript", "")
        confidence = alt.get("confidence", 1.0)
        duration = data.get("metadata", {}).get("duration", 0.0)

        speaker_segments: List[Dict[str, Any]] = []
        utterances = results.get("utterances", [])

        if utterances:
            for utt in utterances:
                speaker_label = f"Speaker {utt.get('speaker', 0)}"
                speaker_segments.append(
                    SpeakerSegment(
                        speaker=speaker_label,
                        text=utt.get("transcript", "").strip(),
                        start=round(utt.get("start", 0.0), 2),
                        end=round(utt.get("end", 0.0), 2)
                    ).to_dict()
                )
        elif alt.get("words"):
            current_speaker = None
            current_words: List[str] = []
            seg_start = 0.0
            seg_end = 0.0

            for w in alt.get("words", []):
                spk = w.get("speaker", 0)
                if current_speaker is None:
                    current_speaker = spk
                    seg_start = w.get("start", 0.0)

                if spk != current_speaker:
                    speaker_segments.append(
                        SpeakerSegment(
                            speaker=f"Speaker {current_speaker}",
                            text=" ".join(current_words),
                            start=round(seg_start, 2),
                            end=round(seg_end, 2)
                        ).to_dict()
                    )
                    current_speaker = spk
                    current_words = [w.get("word", "")]
                    seg_start = w.get("start", 0.0)
                else:
                    current_words.append(w.get("word", ""))
                    seg_end = w.get("end", 0.0)

            if current_words:
                speaker_segments.append(
                    SpeakerSegment(
                        speaker=f"Speaker {current_speaker}",
                        text=" ".join(current_words),
                        start=round(seg_start, 2),
                        end=round(seg_end, 2)
                    ).to_dict()
                )

        return TranscriptionResult(
            transcript=full_transcript,
            duration=round(duration, 2),
            confidence=round(confidence * 100, 1),
            speaker_segments=speaker_segments
        )
