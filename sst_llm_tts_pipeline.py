import os
import asyncio
from dotenv import load_dotenv
from prompt import instructions
from rag_api_client import query_rag_knowledge

from livekit import agents
from livekit.agents import (
    Agent,
    AgentSession,
    JobContext,
    RoomInputOptions,
)
from livekit.plugins import (
    deepgram,
    elevenlabs,
    google as livekit_google_llm,
    noise_cancellation,
    silero,
)
from livekit.plugins.turn_detector.multilingual import MultilingualModel

import logging
from datetime import datetime

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

load_dotenv()

elevenlabs_api_key = os.getenv("ELEVENLABS_API_KEY")
gemini_api_key = os.getenv("GEMINI_API_KEY")

if not elevenlabs_api_key or not gemini_api_key:
    logging.warning("⚠️ Missing API keys. Check your .env file.")

AGENT_INSTRUCTIONS = instructions()

# --- RAG configuration ---
RAG_TRIGGER_KEYWORDS = [
    "services", "solutions", "what do you do", "how does your software work", "company info",
    "pricing", "tools", "your clients", "team", "experience", "support", "features", "faq",
    "who are you", "business", "your work", "background", "offering"
]

def should_use_rag(query: str) -> bool:
    return any(keyword in query.lower() for keyword in RAG_TRIGGER_KEYWORDS)
# -------------------------


class ColdCallingAgent(Agent):
    def __init__(self) -> None:
        super().__init__(instructions=AGENT_INSTRUCTIONS)

    async def on_speech_to_text(self, ctx: agents.RunContext, text: str):
        if not text:
            logging.info("[User]: (No input received)")
            return

        logging.info(f"[User]: {text}")

        use_rag = should_use_rag(text)
        rag_data = ""
        if use_rag:
            try:
                logging.info("[Agent] Querying RAG system...")
                rag_data = await query_rag_knowledge(text)
                if rag_data and rag_data != "Sorry, I couldn't find an answer.":
                    logging.info(f"[RAG Data]: {rag_data[:100]}...")
                else:
                    logging.info("[RAG Data]: No relevant info found or RAG error.")
            except Exception as e:
                logging.error(f"[RAG ERROR]: {e}")
                rag_data = ""

        system_prompt = AGENT_INSTRUCTIONS
        if rag_data:
            system_prompt += f"\n\nHere is some internal knowledge to help you answer:\n{rag_data.strip()}"

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": text}
        ]

        agent_reply_text = ""

        try:
            llm_response_stream = await ctx.llm.chat(messages=messages)

            async for chunk in llm_response_stream:
                agent_reply_text += chunk.delta

        except Exception as e:
            logging.error(f"[LLM ERROR]: {e}")
            return

        if agent_reply_text:
            logging.info(f"[Agent]: {agent_reply_text}")
            try:
                await ctx.say(agent_reply_text)
            except Exception as e:
                logging.error(f"[TTS ERROR]: {e}")
        else:
            logging.warning("[Agent]: No response generated.")


async def entrypoint(ctx: JobContext):
    try:
        session = AgentSession(
            stt=deepgram.STT(model="nova-3", language="en-US"),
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
            filename = f"/tmp/transcript_{ctx.room.name}_{current_date}.json"
            try:
                with open(filename, 'w') as f:
                    json.dump(session.history.to_dict(), f, indent=2)
                print(f"📝 Transcript saved to: {filename}")
            except Exception as e:
                print(f"❌ Failed to save transcript: {e}")

        ctx.add_shutdown_callback(write_transcript)

        await session.start(
            room=ctx.room,
            agent=ColdCallingAgent(),
            room_input_options=RoomInputOptions(
                noise_cancellation=noise_cancellation.BVC(),
            ),
        )

        await ctx.connect()

        await session.generate_reply(
            instructions="Greet the user warmly, introduce yourself as Sarah from Saeedan Technology, and offer your assistance as a cold calling sales agent, asking if you can tell them more about Saeedan's services."
        )

        await asyncio.Future()

    except Exception as e:
        logging.critical(f"[ENTRYPOINT ERROR]: {e}")


if __name__ == "__main__":
    agents.cli.run_app(agents.WorkerOptions(entrypoint_fnc=entrypoint))







































# # sst_llm_tts_pipeline.py

# import os
# import asyncio
# from dotenv import load_dotenv
# from prompt import instructions
# from rag_api_client import query_rag_knowledge

# from livekit import agents
# from livekit.agents import (
#     Agent,
#     AgentSession,
#     JobContext,
#     RoomInputOptions,
# )
# from livekit.plugins import (
#     deepgram,
#     elevenlabs,
#     google as livekit_google_llm,
#     noise_cancellation,
#     silero,
# )
# from livekit.plugins.turn_detector.multilingual import MultilingualModel

# load_dotenv()
# elevenlabs_api_key = os.getenv("ELEVENLABS_API_KEY")
# gemini_api_key = os.getenv("GEMINI_API_KEY")

# # print(elevenlabs_api_key)
# # print(gemini_api_key)

# AGENT_INSTRUCTIONS = instructions()

# # --- RAG configuration ---
# RAG_TRIGGER_KEYWORDS = [
#     "services", "solutions", "what do you do", "how does your software work", "company info",
#     "pricing", "tools", "your clients", "team", "experience", "support", "features", "faq",
#     "who are you", "business", "your work", "background", "offering"
# ]

# def should_use_rag(query: str) -> bool:
#     return any(keyword in query.lower() for keyword in RAG_TRIGGER_KEYWORDS)
# # -------------------------

# class ColdCallingAgent(Agent):
#     def __init__(self) -> None:
#         super().__init__(instructions=AGENT_INSTRUCTIONS)

#     async def on_speech_to_text(self, ctx: agents.RunContext, text: str):
#         if not text:
#             return

#         print(f"[User]: {text}")

#         use_rag = should_use_rag(text)
#         rag_data = ""
#         if use_rag:
#             print("[Agent] Querying RAG system...")
#             rag_data = await query_rag_knowledge(text)
#             if rag_data and rag_data != "Sorry, I couldn't find an answer.":
#                 print(f"[RAG Data]: {rag_data[:100]}...")
#             else:
#                 print("[RAG Data]: No relevant info found or RAG error.")

#         # Build LLM messages using dicts
#         system_prompt = AGENT_INSTRUCTIONS
#         if rag_data:
#             system_prompt += f"\n\nHere is some internal knowledge to help you answer:\n{rag_data.strip()}"

#         messages = [
#             {"role": "system", "content": system_prompt},
#             {"role": "user", "content": text}
#         ]

#         llm_response_stream = await ctx.llm.chat(messages=messages)

#         agent_reply_text = ""
#         async for chunk in llm_response_stream:
#             agent_reply_text += chunk.delta

#         if agent_reply_text:
#             print(f"[Agent]: {agent_reply_text}")
#             await ctx.say(agent_reply_text)
#         else:
#             print("[Agent]: No response generated.")

# async def entrypoint(ctx: JobContext):
#     session = AgentSession(
#         stt=deepgram.STT(model="nova-3", language="en-US"),
#         llm=livekit_google_llm.LLM(model="gemini-1.5-flash"),
#         tts=elevenlabs.TTS(
#             model="eleven_multilingual_v2",
#             voice_id=os.getenv("ELEVENLABS_VOICE_ID", "EXAVITQu4vr4xnSDxMaL")
#         ),
#         vad=silero.VAD.load(),
#         turn_detection=MultilingualModel(),
#     )

#     await session.start(
#         room=ctx.room,
#         agent=ColdCallingAgent(),
#         room_input_options=RoomInputOptions(
#             noise_cancellation=noise_cancellation.BVC(),
#         ),
#     )

#     await ctx.connect()

#     await session.generate_reply(
#         instructions="Greet the user warmly, introduce yourself as Sarah from Saeedan Technology, and offer your assistance as a cold calling sales agent, asking if you can tell them more about Saeedan's services."
#     )

#     await asyncio.Future()

# if __name__ == "__main__":
#     agents.cli.run_app(agents.WorkerOptions(entrypoint_fnc=entrypoint))
