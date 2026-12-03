# tts_elevenlabs.py

import requests
import os
from dotenv import load_dotenv
from typing import Generator

load_dotenv()

ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
ELEVENLABS_VOICE_ID = os.getenv("ELEVENLABS_VOICE_ID", "EXAVITQu4vr4xnSDxMaL")  # Default voice
ELEVENLABS_STREAM_URL = f"https://api.elevenlabs.io/v1/text-to-speech/{ELEVENLABS_VOICE_ID}/stream"

HEADERS = {
    "xi-api-key": ELEVENLABS_API_KEY,
    "Content-Type": "application/json"
}


def generate_tts_audio(text: str) -> bytes:
    """
    Generate audio from ElevenLabs and return raw mp3 bytes.
    """
    payload = {
        "text": text,
        "voice_settings": {
            "stability": 0.7,
            "similarity_boost": 0.75
        }
    }

    response = requests.post(ELEVENLABS_STREAM_URL, headers=HEADERS, json=payload)
    
    if response.status_code == 200:
        return response.content
    else:
        raise Exception(f"ElevenLabs TTS failed: {response.status_code} - {response.text}")


def stream_audio_bytes(text: str) -> Generator[bytes, None, None]:
    """
    Stream audio chunks as they come from ElevenLabs (for real-time).
    """
    payload = {
        "text": text,
        "voice_settings": {
            "stability": 0.7,
            "similarity_boost": 0.75
        }
    }

    response = requests.post(ELEVENLABS_STREAM_URL, headers=HEADERS, json=payload, stream=True)

    if response.status_code != 200:
        raise Exception(f"ElevenLabs streaming failed: {response.status_code} - {response.text}")

    for chunk in response.iter_content(chunk_size=1024):
        if chunk:
            yield chunk
