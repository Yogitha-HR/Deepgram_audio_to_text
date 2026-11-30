# Deepgram Audio-to-Text Studio

A speech-to-text web application using Python, Streamlit, and Deepgram Nova-3 API supporting audio file upload, live microphone recording, and automatic speaker diarization.

## Project Structure

```text
deepgram_audio_transcriber/
├── backend/
│   ├── __init__.py
│   └── converter.py       # Deepgram API connection & transcription logic
├── frontend/
│   ├── __init__.py
│   └── app.py             # Streamlit web interface with upload & live mic
├── app.py                 # Root application launcher
├── requirements.txt       # Project dependencies
├── .env                   # Environment credentials
├── .gitignore             # Git ignore rules
└── README.md              # Project documentation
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
- **Input Options:** Audio file upload (.mp3, .wav, .m4a, .ogg, .flac) or live microphone recording.
- **Deepgram Nova-3:** Sub-second cloud speech-to-text transcription.
- **Speaker Diarization:** Automatic separation of Speaker 0 and Speaker 1.
- **Export:** Instant download as .txt.
