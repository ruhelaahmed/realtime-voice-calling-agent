# stt_deepgram.py

import os
import websockets
import websockets.client
import asyncio
import json
from dotenv import load_dotenv
from typing import Optional

load_dotenv()

DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY")
DEEPGRAM_WS_URL = "wss://api.deepgram.com/v1/listen"

# Real-time STT Function
async def transcribe_stream(audio_bytes: bytes) -> Optional[str]:
    """
    Sends audio bytes to Deepgram's Nova-3 model and returns transcript.

    """

    try:
        async with websockets.client.connect(
            DEEPGRAM_WS_URL,
            extra_headers={"Authorization": f"Token {DEEPGRAM_API_KEY}"},
            ping_interval=None
        ) as ws:

            # 1. Send Deepgram configuration
            config = {
                "type": "StartStream",
                "encoding": "linear16",
                "sample_rate": 16000,
                "language": "en-US",
                "model": "nova-3",
                "interim_results": False, # partial transcripts: False
                "smart_format": True,
                "utterance_end_ms": 3000
            }
            await ws.send(json.dumps(config))

            # 2. Send audio bytes
            await ws.send(audio_bytes)

            # 3. Close the stream
            await ws.send(json.dumps({"type": "StopStream"}))

            # 4. Listen for final result
            full_text = ""
            while True:
                try:
                    response = await asyncio.wait_for(ws.recv(), timeout=3)
                except asyncio.TimeoutError:
                    break

                result = json.loads(response)

                if "channel" in result and "alternatives" in result["channel"]:
                    alternatives = result["channel"]["alternatives"]
                    if alternatives:
                        transcript = alternatives[0].get("transcript", "").strip()
                        if transcript:
                            full_text += transcript + " "

            return full_text.strip()

    except Exception as e:
        print(f"[STT Error] {e}")
        return None
