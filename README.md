# 🎙️ Deepgram Audio-to-Text Studio

A production-ready **Audio-to-Text Converter** built in Python using **Deepgram's Cloud Voice AI (Nova-3 & Nova-2 models)**. Converts spoken audio into accurate, punctuated text with automatic speaker diarization in seconds.

---

## 🧭 Architecture

```
                       [ Audio File (.mp3, .wav, .m4a, .ogg) ]
                                         │
                                         ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│ BACKEND: converter.py                                                           │
│ - Defensive file validation (extension, size > 1KB)                             │
│ - Connects to Deepgram REST API via DeepgramClient                              │
│ - Configures Nova-3 / Nova-2 with smart_format=True and diarize=True            │
│ - Parses JSON response into full text and speaker turns                         │
└────────────────────────────────────────┬────────────────────────────────────────┘
                                         │
                                         ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│ FRONTEND: app.py (Streamlit)                                                    │
│ - Drag-and-drop audio file uploader & audio player                              │
│ - Live transcription timer & confidence metrics                                 │
│ - Full transcript view & interactive speaker breakdown cards                    │
│ - One-click export to .txt and structured .json                                │
└─────────────────────────────────────────────────────────────────────────────────┘
```

---

## 📂 Project Structure

```text
deepgram_audio_transcriber/
│
├── converter.py       # Core transcription engine interfacing with Deepgram API
├── app.py             # Streamlit web interface with drag-and-drop & playback
├── requirements.txt   # Project dependencies
├── .env.example       # Template for API credentials
├── .gitignore         # Keeps secret API keys & cache files off GitHub
└── README.md          # Project documentation
```

---

## 🚀 Setup & Execution

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Your API Key
Create a `.env` file from the template:
```bash
cp .env.example .env
```
Add your free Deepgram API key inside `.env`:
```text
DEEPGRAM_API_KEY=your_actual_key_here
```

### 3. Launch the Web Application
```bash
streamlit run app.py
```
Open `http://localhost:8501` in your browser.

---

## 🌟 Key Features

* **Sub-Second Latency:** Transcribes long audio recordings in 2–5 seconds using Deepgram Nova-3.
* **Speaker Diarization:** Identifies and separates distinct speakers (`Speaker 0`, `Speaker 1`).
* **Smart Formatting:** Automatic punctuation, capitalization, and paragraph spacing.
* **Format Support:** Supports `.mp3`, `.wav`, `.m4a`, `.ogg`, `.flac`, `.aac`, and `.webm`.
* **Export Options:** One-click download as plain text (`.txt`) or structured JSON with timestamps.
