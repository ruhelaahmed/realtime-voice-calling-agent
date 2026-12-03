# livekit_agent.py

import os
import uuid
import json
import asyncio
import websockets
import jwt

from datetime import datetime, timedelta
from dotenv import load_dotenv

from stt_deepgram import transcribe_stream
from llm_gemini import get_agent_response
from tts_elevenlabs import generate_tts_audio, stream_audio_bytes

load_dotenv()

LIVEKIT_API_KEY = os.getenv("LIVEKIT_API_KEY")
LIVEKIT_API_SECRET = os.getenv("LIVEKIT_API_SECRET")
LIVEKIT_URL = os.getenv("LIVEKIT_URL").replace("https://", "wss://").rstrip("/")  # no /rtc
# print(f"[LiveKit] Using URL: {LIVEKIT_URL}")
# =======================
# JWT Token Generation
# =======================
def generate_livekit_token(identity: str, room: str) -> str:
    payload = {
        "jti": str(uuid.uuid4()),
        "iss": LIVEKIT_API_KEY,
        "sub": identity,
        "nbf": datetime.utcnow(),
        "exp": datetime.utcnow() + timedelta(hours=1),
        "video": {
            "roomJoin": True,
            "room": room,
            "canPublish": True,
            "canSubscribe": True,
        }
    }
    token = jwt.encode(payload, LIVEKIT_API_SECRET, algorithm="HS256")
    return token if isinstance(token, str) else token.decode("utf-8")


# =======================
# Start LiveKit Session
# =======================
async def start_livekit_session(room_name: str, customer_name: str, phone_number: str):
    identity = f"SaeedanTech-{uuid.uuid4().hex[:6]}"
    token = generate_livekit_token(identity, room_name)
    ws_url = f"{LIVEKIT_URL}/rtc?access_token={token}"

    print(f"[LiveKit] Connecting to room: {room_name} as {identity}")
    print(f"[LiveKit] WebSocket: {ws_url}")
    print(f"[LiveKit] Generated JWT: {token}")

    try:
        async with websockets.connect(ws_url, ping_interval=None) as ws:
            await livekit_audio_bot(ws, identity, room_name, customer_name)
            return {
                "room": room_name,
                "identity": identity,
                "customer": customer_name
            }
    except Exception as e:
        print(f"[LiveKit Error] {e}")
        raise


# =======================
# Live Audio Bot Loop
# =======================
async def livekit_audio_bot(ws, identity: str, room: str, customer_name: str):
    print("[Bot] Connected. Waiting for audio tracks...")

    # LiveKit will send JSON and binary frames; handle them accordingly
    while True:
        try:
            message = await ws.recv()

            if isinstance(message, bytes):
                # Received audio stream
                transcript = await transcribe_stream(message)
                if not transcript:
                    continue

                print(f"[User 🗣️]: {transcript}")

                response = await get_agent_response(transcript, customer_name)
                print(f"[Agent 🤖]: {response}")

                audio = await generate_tts_audio(response)
                await stream_audio_bytes(ws, audio)

            else:
                # JSON control messages
                try:
                    event = json.loads(message)
                    kind = event.get("type") or event.get("event")
                    if kind:
                        print(f"[LiveKit Event] {kind}: {event}")
                except json.JSONDecodeError:
                    print("[LiveKit] Non-JSON message received")

        except websockets.ConnectionClosed as e:
            print(f"[LiveKit] Connection closed: {e}")
            break
        except Exception as e:
            print(f"[LiveKit Bot Error] {e}")


































# # livekit_agent.py

# import os
# import asyncio
# import websockets
# import jwt
# import uuid
# import json

# from datetime import datetime, timedelta
# from dotenv import load_dotenv

# from stt_deepgram import transcribe_stream
# from llm_gemini import get_agent_response
# from tts_elevenlabs import generate_tts_audio, stream_audio_bytes

# load_dotenv()

# LIVEKIT_API_KEY = os.getenv("LIVEKIT_API_KEY")
# LIVEKIT_API_SECRET = os.getenv("LIVEKIT_API_SECRET")
# LIVEKIT_URL = os.getenv("LIVEKIT_URL")
# # LIVEKIT_URL = os.getenv("LIVEKIT_URL", "").replace("https://", "wss://") + "/rtc"

# # JWT Token Generation

# def create_jwt(identity: str, room: str) -> str:
#     payload = {
#         "jti": str(uuid.uuid4()),
#         "iss": LIVEKIT_API_KEY,
#         "sub": identity,
#         "nbf": datetime.utcnow(),
#         "exp": datetime.utcnow() + timedelta(hours=1),
#         "video": {
#             "roomJoin": True,
#             "room": room,
#             "canPublish": True,
#             "canSubscribe": True,
#         }
#     }
#     token = jwt.encode(payload, LIVEKIT_API_SECRET, algorithm="HS256")
#     return token

# # Audio Bot Logic

# async def start_livekit_session(room_name: str, customer_name: str, phone_number: str):
#     identity = f"SaeedanTech-{uuid.uuid4().hex[:6]}"
#     token = create_jwt(identity, room_name)
#     ws_url = f"{LIVEKIT_URL}?access_token={token}"

#     print(f"[LiveKit] Connecting to room: {room_name} as {identity}")
#     print(f"[Debug] WebSocket URL: {ws_url}")
#     print(f"Generated JWT: {token}")
#     print(f"Connecting to: {ws_url}")

#     async with websockets.connect(ws_url) as ws:
#         print("[LiveKit] Connected to audio stream.")

#         # Start bot loop
#         await live_audio_loop(ws, identity, room_name, customer_name)

#         return {
#             "room": room_name,
#             "identity": identity,
#             "customer": customer_name
#         }

# # Audio Handler Core Loop

# async def live_audio_loop(ws, bot_id: str, room: str, customer_name: str):
#     print("[Bot] Ready to stream audio...")

#     async for message in ws:
#         if isinstance(message, bytes):
#             # Assume incoming audio chunk
#             text = await transcribe_stream(message)
#             if not text:
#                 continue

#             print(f"[User]: {text}")

#             # Send to Gemini + RAG for response
#             agent_reply = await get_agent_response(text, customer_name)
#             print(f"[Agent]: {agent_reply}")

#             # Convert to speech (ElevenLabs TTS)
#             tts_audio_bytes = await generate_tts_audio(agent_reply)

#             # Stream voice back to caller
#             await stream_audio_bytes(ws, tts_audio_bytes)

