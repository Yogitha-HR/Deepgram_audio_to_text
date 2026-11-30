"""
Configuration and environment variable management.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Path to project root and .env file
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
ENV_PATH = ROOT_DIR / ".env"

load_dotenv(dotenv_path=ENV_PATH)

SUPPORTED_AUDIO_FORMATS = [".mp3", ".wav", ".m4a", ".ogg", ".flac", ".aac", ".webm"]
DEFAULT_MODEL = "nova-3"
FALLBACK_MODEL = "nova-2"
DEEPGRAM_API_URL = "https://api.deepgram.com/v1/listen"
MIN_FILE_SIZE_BYTES = 1024


def get_api_key() -> str:
    """
    Retrieves the Deepgram API key from environment variables.
    """
    key = os.getenv("DEEPGRAM_API_KEY", "")
    return key.strip()
