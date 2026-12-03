from dotenv import load_dotenv
import json
import os
import asyncio
from datetime import datetime

from livekit import agents
from livekit.agents import AgentSession, Agent, RoomInputOptions
from livekit.plugins import (
    google as livekit_google_llm,
    elevenlabs,
    deepgram,
    noise_cancellation,
    silero,
)
from livekit.plugins.turn_detector.multilingual import MultilingualModel

load_dotenv()

class Assistant(agents.Agent):
    def __init__(self) -> None:
        super().__init__(instructions="You are a helpful voice AI assistant.")

async def entrypoint(ctx: agents.JobContext):
    session = AgentSession(
        stt=deepgram.STT(model="nova-3", language="multi"),
        llm=livekit_google_llm.LLM(model="gemini-1.5-flash"),
        tts=elevenlabs.TTS(
            model="eleven_multilingual_v2",
            voice_id=os.getenv("ELEVENLABS_VOICE_ID", "EXAVITQu4vr4xnSDxMaL")
        ),
        vad=silero.VAD.load(),
        turn_detection=MultilingualModel(),
    )

    # ✅ Add transcript-saving callback
    async def write_transcript():
        current_date = datetime.now().strftime("%Y%m%d_%H%M%S")

        filename = f"transcript_{ctx.room.name}_{current_date}.json"
        try:
            with open(filename, 'w') as f:
                json.dump(session.history.to_dict(), f, indent=2)
            print(f"📝 Transcript saved to: {filename}")
        except Exception as e:
            print(f"❌ Failed to save transcript: {e}")

    ctx.add_shutdown_callback(write_transcript)

    # ✅ Start the session
    await session.start(
        room=ctx.room,
        agent=Assistant(),
        room_input_options=RoomInputOptions(
            noise_cancellation=noise_cancellation.BVC()
        ),
    )

    # ✅ Initial greeting
    await session.generate_reply(
        instructions="Greet the user and offer your assistance."
    )

if __name__ == "__main__":
    agents.cli.run_app(agents.WorkerOptions(entrypoint_fnc=entrypoint))
