"""
Data models and schemas for transcription results.
"""

from dataclasses import dataclass, asdict
from typing import List, Dict, Any


@dataclass
class SpeakerSegment:
    """Represents a spoken segment by a specific speaker."""
    speaker: str
    text: str
    start: float
    end: float

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class TranscriptionResult:
    """Complete transcription outcome with metrics and speaker breakdown."""
    transcript: str
    duration: float
    confidence: float
    speaker_segments: List[Dict[str, Any]]

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
