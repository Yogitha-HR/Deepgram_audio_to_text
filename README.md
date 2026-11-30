# Deepgram Audio-to-Text Studio

An enterprise-grade Speech-to-Text web application using Python, Streamlit, and Deepgram Nova-3 API supporting audio upload, live microphone recording, and automatic speaker diarization.

## Architecture

This project follows the **Enterprise Layered Architecture Pattern** (Config, Models, Services, Controllers, and Frontend):

```text
deepgram_audio_transcriber/
│
├── backend/
│   ├── config/
│   │   ├── __init__.py
│   │   └── settings.py       # API configuration, environment keys & whitelists
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   └── schema.py         # Data structures (TranscriptionResult, SpeakerSegment)
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   └── deepgram_service.py # Deepgram Cloud REST API communication (Nova-3)
│   │
│   ├── controllers/
│   │   ├── __init__.py
│   │   └── transcription_controller.py # File validation, orchestration & parsing
│   │
│   └── __init__.py
│
├── frontend/
│   ├── __init__.py
│   └── app.py                # Streamlit UI with file upload & live mic recording
│
├── app.py                    # Root entry point launcher
├── requirements.txt          # Python dependencies
├── .env                      # API Credentials (shielded by .gitignore)
├── .gitignore                # Git ignore rules
└── README.md                 # Project documentation
```

## Setup & Running

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Add your Deepgram API key in `.env`:
```text
DEEPGRAM_API_KEY=your_api_key_here
```

3. Run the application:
```bash
streamlit run frontend/app.py
```
*(Or simply `streamlit run app.py`)*

## Features
- **Layered Architecture:** Strict decoupling of Config, Models, Services, Controllers, and Frontend.
- **Dual Input Modes:** Audio file upload (.mp3, .wav, .m4a, .ogg, .flac) or live microphone speech.
- **Deepgram Nova-3:** Sub-second speech recognition with automatic punctuation.
- **Speaker Diarization:** Distinguishes multiple voices with timestamps.
- **Export:** Instant one-click download as plain text (.txt).
