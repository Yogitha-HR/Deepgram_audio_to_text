"""
Audio transcription engine interfacing with Deepgram Nova API.
"""

import os
import requests
from pathlib import Path
from typing import Dict, Any, List
from dotenv import load_dotenv

# Load .env explicitly from project root
ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(dotenv_path=ROOT_DIR / ".env")

SUPPORTED_AUDIO_FORMATS = [".mp3", ".wav", ".m4a", ".ogg", ".flac", ".aac", ".webm"]


class AudioValidationError(Exception):
    """Raised when the audio file fails validation checks."""
    pass


def validate_audio_file(file_path: str) -> None:
    """
    Validates audio file existence, extension, and non-empty size.
    """
    if not os.path.exists(file_path):
        raise AudioValidationError(f"File not found: '{file_path}'")

    ext = os.path.splitext(file_path)[1].lower()
    if ext not in SUPPORTED_AUDIO_FORMATS:
        raise AudioValidationError(
            f"Unsupported format '{ext}'. Supported: {', '.join(SUPPORTED_AUDIO_FORMATS)}"
        )

    file_size = os.path.getsize(file_path)
    if file_size < 1024:
        raise AudioValidationError(
            f"File too small ({file_size} bytes). Likely empty or corrupted."
        )


def transcribe_audio_deepgram(
    file_path: str,
    api_key: str = None,
    model: str = "nova-3",
    diarize: bool = True
) -> Dict[str, Any]:
    """
    Transcribes an audio file using Deepgram's REST API.
    
    Returns:
        dict: {
            "transcript": str,
            "duration": float,
            "speaker_segments": list of dicts,
            "confidence": float
        }
    """
    validate_audio_file(file_path)

    key = api_key or os.getenv("DEEPGRAM_API_KEY")
    if not key or key.strip() == "":
        raise ValueError(
            "Deepgram API key is missing. Set it in .env or provide it directly."
        )

    key = key.strip()

    # Determine audio mime-type from extension
    ext = os.path.splitext(file_path)[1].lower()
    mime_map = {
        ".mp3": "audio/mp3",
        ".wav": "audio/wav",
        ".m4a": "audio/m4a",
        ".ogg": "audio/ogg",
        ".flac": "audio/flac",
        ".aac": "audio/aac",
        ".webm": "audio/webm"
    }
    content_type = mime_map.get(ext, "audio/*")

    headers = {
        "Authorization": f"Token {key}",
        "Content-Type": content_type
    }

    params = {
        "model": model,
        "smart_format": "true",
        "punctuate": "true",
        "diarize": "true" if diarize else "false",
        "utterances": "true"
    }

    url = "https://api.deepgram.com/v1/listen"

    with open(file_path, "rb") as audio_file:
        audio_data = audio_file.read()

    response = requests.post(url, headers=headers, params=params, data=audio_data)

    # Fallback to nova-2 if model tier does not allow nova-3
    if response.status_code == 400 and model != "nova-2":
        params["model"] = "nova-2"
        response = requests.post(url, headers=headers, params=params, data=audio_data)

    if response.status_code != 200:
        error_msg = response.text
        try:
            err_json = response.json()
            error_msg = err_json.get("err_msg") or err_json.get("message") or error_msg
        except Exception:
            pass
        raise RuntimeError(f"Deepgram API Error ({response.status_code}): {error_msg}")

    data = response.json()
    results = data.get("results", {})
    channels = results.get("channels", [])

    if not channels or not channels[0].get("alternatives"):
        return {"transcript": "", "duration": 0.0, "speaker_segments": [], "confidence": 0.0}

    alt = channels[0]["alternatives"][0]
    full_transcript = alt.get("transcript", "")
    confidence = alt.get("confidence", 1.0)
    duration = data.get("metadata", {}).get("duration", 0.0)

    # Format speaker segments
    speaker_segments = []
    utterances = results.get("utterances", [])

    if utterances:
        for utt in utterances:
            speaker_label = f"Speaker {utt.get('speaker', 0)}"
            speaker_segments.append({
                "speaker": speaker_label,
                "text": utt.get("transcript", "").strip(),
                "start": round(utt.get("start", 0.0), 2),
                "end": round(utt.get("end", 0.0), 2)
            })
    elif alt.get("words"):
        current_speaker = None
        current_words = []
        seg_start = 0.0
        seg_end = 0.0

        for w in alt.get("words", []):
            spk = w.get("speaker", 0)
            if current_speaker is None:
                current_speaker = spk
                seg_start = w.get("start", 0.0)

            if spk != current_speaker:
                speaker_segments.append({
                    "speaker": f"Speaker {current_speaker}",
                    "text": " ".join(current_words),
                    "start": round(seg_start, 2),
                    "end": round(seg_end, 2)
                })
                current_speaker = spk
                current_words = [w.get("word", "")]
                seg_start = w.get("start", 0.0)
            else:
                current_words.append(w.get("word", ""))
                seg_end = w.get("end", 0.0)

        if current_words:
            speaker_segments.append({
                "speaker": f"Speaker {current_speaker}",
                "text": " ".join(current_words),
                "start": round(seg_start, 2),
                "end": round(seg_end, 2)
            })

    return {
        "transcript": full_transcript,
        "duration": round(duration, 2),
        "speaker_segments": speaker_segments,
        "confidence": round(confidence * 100, 1)
    }
