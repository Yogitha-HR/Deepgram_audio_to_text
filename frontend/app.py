"""
Streamlit web application for Deepgram audio-to-text transcription.
"""

import os
import sys
import json
import time
import tempfile
from pathlib import Path
import streamlit as st
from dotenv import load_dotenv

# Ensure project root is in sys.path so backend imports work reliably
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

# Load environment variables from project root
load_dotenv(dotenv_path=ROOT_DIR / ".env")

from backend.converter import (
    transcribe_audio_deepgram,
    SUPPORTED_AUDIO_FORMATS,
    AudioValidationError
)

st.set_page_config(
    page_title="Deepgram Audio-to-Text Studio",
    page_icon="🎙️",
    layout="wide"
)

# Custom Styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1E293B;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        color: #64748B;
        font-size: 1.05rem;
        margin-bottom: 1.5rem;
    }
    .speaker-card {
        background-color: #F8FAFC;
        border-left: 4px solid #3B82F6;
        padding: 0.75rem 1rem;
        border-radius: 6px;
        margin-bottom: 0.6rem;
    }
    .speaker-name {
        font-weight: 600;
        color: #1E40AF;
        font-size: 0.95rem;
    }
    .speaker-timestamp {
        color: #94A3B8;
        font-size: 0.8rem;
        margin-left: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-header">🎙️ Deepgram Audio-to-Text Studio</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Fast speech-to-text with automatic speaker diarization powered by Deepgram Nova-3.</div>', unsafe_allow_html=True)

# Sidebar Configuration
with st.sidebar:
    st.header("⚙️ Configuration")
    
    env_key = os.getenv("DEEPGRAM_API_KEY", "")
    api_key_input = st.text_input(
        "Deepgram API Key",
        value=env_key,
        type="password",
        help="Reads automatically from .env or enter here"
    )
    
    if api_key_input:
        st.success("API Key detected")
    else:
        st.warning("Please provide your Deepgram API Key")

    st.markdown("---")
    model_choice = st.selectbox(
        "AI Model",
        options=["nova-3", "nova-2"],
        index=0,
        help="Nova-3 is the newest flagship model; Nova-2 is the ultra-fast established model."
    )
    
    diarize_toggle = st.checkbox(
        "Enable Speaker Diarization",
        value=True,
        help="Detects distinct voices (Speaker 0, Speaker 1)."
    )

# Input Mode Selection: Upload vs Live Mic
input_mode = st.radio(
    "Choose Audio Source:",
    options=["📁 Upload Audio File", "🎤 Record from Microphone"],
    horizontal=True
)

audio_bytes = None
file_extension = ".wav"

if input_mode == "📁 Upload Audio File":
    uploaded_file = st.file_uploader(
        "Upload Audio Recording",
        type=[fmt.replace(".", "") for fmt in SUPPORTED_AUDIO_FORMATS],
        help="Supports MP3, WAV, M4A, OGG, FLAC"
    )
    if uploaded_file:
        audio_bytes = uploaded_file.read()
        file_extension = os.path.splitext(uploaded_file.name)[1].lower()
        st.audio(audio_bytes, format=uploaded_file.type)

else:
    st.write("Click the microphone to record your voice:")
    if hasattr(st, "audio_input"):
        mic_recording = st.audio_input("Record voice")
        if mic_recording:
            audio_bytes = mic_recording.read()
            file_extension = ".wav"
            st.audio(audio_bytes, format="audio/wav")
    else:
        st.info("Direct microphone input is available in Streamlit 1.37+. You can also record voice using Windows Sound Recorder and upload above.")

if audio_bytes:
    col_btn, _ = st.columns([1, 4])
    with col_btn:
        start_btn = st.button("🚀 Transcribe Audio", type="primary", use_container_width=True)

    if start_btn:
        if not api_key_input:
            st.error("Please ensure your Deepgram API Key is set in .env or the left sidebar.")
        else:
            with st.spinner(f"Transcribing audio with Deepgram {model_choice}..."):
                # Write audio bytes to temporary file for backend processing
                with tempfile.NamedTemporaryFile(delete=False, suffix=file_extension) as tmp_file:
                    tmp_file.write(audio_bytes)
                    tmp_path = tmp_file.name

                try:
                    start_time = time.time()
                    result = transcribe_audio_deepgram(
                        file_path=tmp_path,
                        api_key=api_key_input,
                        model=model_choice,
                        diarize=diarize_toggle
                    )
                    elapsed = round(time.time() - start_time, 2)
                    st.session_state["transcription_result"] = result
                    st.session_state["transcription_time"] = elapsed
                    st.success(f"Transcription completed in {elapsed} seconds!")
                except AudioValidationError as e:
                    st.error(f"Validation Error: {e}")
                except Exception as e:
                    st.error(f"Transcription Error: {e}")
                finally:
                    if os.path.exists(tmp_path):
                        os.remove(tmp_path)

# Display Results
if "transcription_result" in st.session_state:
    result = st.session_state["transcription_result"]
    elapsed = st.session_state.get("transcription_time", 0.0)

    # Metrics row
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Processing Time", f"{elapsed} s")
    m2.metric("Audio Duration", f"{result['duration']} s")
    m3.metric("Word Count", len(result["transcript"].split()))
    m4.metric("Confidence", f"{result['confidence']}%")

    st.markdown("---")

    # Output Tabs: Transcript & Speakers
    tab_text, tab_speakers = st.tabs(["📝 Full Transcript", "👥 Speaker Breakdown"])

    with tab_text:
        st.text_area("Full Transcript", value=result["transcript"], height=250)
        st.download_button(
            "⬇️ Download Transcript (.txt)",
            data=result["transcript"],
            file_name="transcript.txt",
            mime="text/plain"
        )

    with tab_speakers:
        if result["speaker_segments"]:
            for seg in result["speaker_segments"]:
                st.markdown(f"""
                <div class="speaker-card">
                    <span class="speaker-name">{seg['speaker']}</span>
                    <span class="speaker-timestamp">[{seg['start']}s - {seg['end']}s]</span>
                    <p style="margin-top: 0.3rem; margin-bottom: 0;">{seg['text']}</p>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("Single speaker detected or diarization not available.")
