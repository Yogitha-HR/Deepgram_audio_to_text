"""
Deepgram API communication service layer.
"""

import requests
from typing import Dict, Any
from backend.config.settings import DEEPGRAM_API_URL, FALLBACK_MODEL


class DeepgramServiceError(Exception):
    """Raised when the Deepgram cloud API returns an error response."""
    pass


class DeepgramService:
    """Service handling direct HTTP communication with Deepgram API."""

    def __init__(self, api_key: str):
        if not api_key or not api_key.strip():
            raise ValueError("Deepgram API Key is required to initialize DeepgramService.")
        self.api_key = api_key.strip()

    def transcribe(
        self,
        audio_data: bytes,
        mime_type: str = "audio/wav",
        model: str = "nova-3",
        diarize: bool = True
    ) -> Dict[str, Any]:
        """
        Sends raw audio bytes to Deepgram Cloud API via HTTPS POST.
        """
        headers = {
            "Authorization": f"Token {self.api_key}",
            "Content-Type": mime_type
        }

        params = {
            "model": model,
            "smart_format": "true",
            "punctuate": "true",
            "diarize": "true" if diarize else "false",
            "utterances": "true"
        }

        response = requests.post(DEEPGRAM_API_URL, headers=headers, params=params, data=audio_data)

        # Fallback to nova-2 if model tier restricts nova-3
        if response.status_code == 400 and model != FALLBACK_MODEL:
            params["model"] = FALLBACK_MODEL
            response = requests.post(DEEPGRAM_API_URL, headers=headers, params=params, data=audio_data)

        if response.status_code != 200:
            error_msg = response.text
            try:
                err_json = response.json()
                error_msg = err_json.get("err_msg") or err_json.get("message") or error_msg
            except Exception:
                pass
            raise DeepgramServiceError(f"Deepgram API Error ({response.status_code}): {error_msg}")

        return response.json()
