"""
Audio transcription engine interfacing with Deepgram Nova-3 API.
"""

import os
from typing import Dict, Any, List
from dotenv import load_dotenv
from deepgram import DeepgramClient, PrerecordedOptions

load_dotenv()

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
    Transcribes an audio file using Deepgram's cloud API.
    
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

    client = DeepgramClient(key.strip())

    with open(file_path, "rb") as audio:
        buffer_data = audio.read()

    payload = {"buffer": buffer_data}

    options = PrerecordedOptions(
        model=model,
        smart_format=True,
        diarize=diarize,
        punctuate=True,
        utterances=True
    )

    try:
        response = client.listen.prerecorded.v("1").transcribe_file(payload, options)
    except Exception as exc:
        # Fallback to nova-2 if model tier restricts nova-3
        if model != "nova-2":
            options.model = "nova-2"
            response = client.listen.prerecorded.v("1").transcribe_file(payload, options)
        else:
            raise exc

    results = response.results
    channels = results.channels
    if not channels or not channels[0].alternatives:
        return {"transcript": "", "duration": 0.0, "speaker_segments": [], "confidence": 0.0}

    alt = channels[0].alternatives[0]
    full_transcript = alt.transcript
    confidence = getattr(alt, "confidence", 1.0)
    duration = getattr(results.metadata, "duration", 0.0)

    # Format speaker segments from utterances
    speaker_segments = []
    if results.utterances:
        for utt in results.utterances:
            speaker_label = f"Speaker {getattr(utt, 'speaker', 0)}"
            speaker_segments.append({
                "speaker": speaker_label,
                "text": utt.transcript.strip(),
                "start": round(getattr(utt, "start", 0.0), 2),
                "end": round(getattr(utt, "end", 0.0), 2)
            })
    elif alt.words:
        # Group words by speaker if utterances not present
        current_speaker = None
        current_words = []
        seg_start = 0.0
        seg_end = 0.0

        for w in alt.words:
            spk = getattr(w, "speaker", 0)
            if current_speaker is None:
                current_speaker = spk
                seg_start = getattr(w, "start", 0.0)

            if spk != current_speaker:
                speaker_segments.append({
                    "speaker": f"Speaker {current_speaker}",
                    "text": " ".join(current_words),
                    "start": round(seg_start, 2),
                    "end": round(seg_end, 2)
                })
                current_speaker = spk
                current_words = [w.word]
                seg_start = getattr(w, "start", 0.0)
            else:
                current_words.append(w.word)
                seg_end = getattr(w, "end", 0.0)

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
