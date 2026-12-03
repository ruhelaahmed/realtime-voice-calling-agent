from fastapi import FastAPI, BackgroundTasks, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from dotenv import load_dotenv
from call_scheduler import start_batch_calls
from twilio_handler import handle_incoming_call, router as twilio_router  # ✅ Import router properly
import os

# Load environment variables
load_dotenv()

app = FastAPI(
    title="AI Cold Calling Agent",
    version="1.0.0",
    description="A FastAPI application for managing AI cold calling sessions using LiveKit and Twilio."
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# MODELS
class BatchCallRequest(BaseModel):
    campaign_id: str
    phonebook_file: str  # Path to phonebook.json

# ROUTES
@app.get("/")
async def root():
    return {"message": "AI Voice Agent is Live"}

@app.post("/call/batch")
async def batch_call(req: BatchCallRequest, background_tasks: BackgroundTasks):
    """
    Starts batch outbound calls using phonebook. These calls will connect via Twilio
    to LiveKit, and then your LiveKit Agent will join.
    """
    background_tasks.add_task(start_batch_calls, req.phonebook_file, req.campaign_id)
    return {"message": f"Campaign {req.campaign_id} started in background"}

@app.post("/call/incoming")
async def twilio_incoming(request: Request):
    """
    Twilio webhook for incoming call (for informational logging, not for TwiML response)
    """
    form_data = await request.form()
    response_data = handle_incoming_call(form_data)
    return JSONResponse(content={"message": "Incoming call registered", "data": response_data})

# Include the Twilio webhook router 
app.include_router(twilio_router)

@app.get("/health")
async def health_check():
    return {"status": "ok"}

































# # main.py

# from fastapi import FastAPI, BackgroundTasks, HTTPException, Request
# from fastapi.middleware.cors import CORSMiddleware
# from fastapi.responses import JSONResponse
# from pydantic import BaseModel
# from dotenv import load_dotenv
# from call_scheduler import start_batch_calls
# from livekit_agent import start_livekit_session
# from twilio_handler import handle_incoming_call
# import os

# # Load environment variables
# load_dotenv()

# app = FastAPI(

#     title="AI Cold Calling Agent", 
#     version="1.0.0",
#     description="A FastAPI application for managing AI cold calling sessions using LiveKit and Twilio."

# )

# # CORS Middleware
# app.add_middleware(

#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"]

# )

# # MODELS
# class LiveCallRequest(BaseModel):
#     customer_name: str
#     room_name: str
#     phone_number: str

# class BatchCallRequest(BaseModel):
#     campaign_id: str
#     phonebook_file: str  # Path to phonebook.json

# # ROUTES
# @app.get("/")
# async def root():
#     return {"message": "AI Voice Agent is Live"}

# @app.post("/call/start")
# async def start_call(req: LiveCallRequest):
#     """
#     Starts a new LiveKit session for a single call
#     """
#     try:
#         session_info = await start_livekit_session(
#             room_name=req.room_name,
#             customer_name=req.customer_name,
#             phone_number=req.phone_number
#         )
#         return JSONResponse(content={"message": "Call started", "session": session_info})
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"Failed to start call: {str(e)}")

# @app.post("/call/batch")
# async def batch_call(req: BatchCallRequest, background_tasks: BackgroundTasks):
#     """
#     Starts batch outbound calls using phonebook
#     """
#     background_tasks.add_task(start_batch_calls, req.phonebook_file, req.campaign_id)
#     return {"message": f"Campaign {req.campaign_id} started in background"}

# @app.post("/call/incoming")
# async def twilio_incoming(request: Request):
#     """
#     Twilio webhook for incoming call
#     """
#     form_data = await request.form()
#     response = await handle_incoming_call(form_data)
#     return JSONResponse(content=response)

# @app.get("/health")
# async def health_check():
#     return {"status": "ok"}









# # main.py

# from fastapi import FastAPI, UploadFile
# from fastapi.responses import FileResponse, JSONResponse
# from prompt import instructions
# from faster_whisper import WhisperModel
# from gtts import gTTS
# from dotenv import load_dotenv
# import os
# import uuid
# import google.generativeai as genai
# import tempfile

# # Load environment variables
# load_dotenv()

# prompt = instructions()

# # Load Gemini API Key
# genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# # Create FastAPI app
# app = FastAPI(title="Cold Calling AI Agent")

# # Load Whisper model for STT (tiny/int8 for fast speed)
# model = WhisperModel("tiny", compute_type="int8")

# # Session context for LLM
# conversation_history = []

# # Agent persona
# AGENT_PERSONA = prompt

# @app.post("/talk")
# async def talk_to_agent(audio: UploadFile):
#     # 1. Save the uploaded audio
#     temp_dir = tempfile.mkdtemp()
#     input_path = os.path.join(temp_dir, f"{uuid.uuid4()}.mp3")
#     with open(input_path, "wb") as f:
#         f.write(await audio.read())

#     # 2. Transcribe audio
#     segments, _ = model.transcribe(input_path)
#     transcription = " ".join([seg.text for seg in segments]).strip()
#     if not transcription:
#         return JSONResponse({"error": "Couldn't understand the audio"}, status_code=400)

#     # 3. Add to conversation history
#     conversation_history.append({"role": "user", "parts": [transcription]})

#     # 4. Generate Gemini response
#     chat = genai.GenerativeModel("gemini-2.0-flash").start_chat(history=[
#         {"role": "user", "parts": [AGENT_PERSONA]},
#         *conversation_history
#     ])
#     gemini_response = chat.send_message(transcription).text.strip()
#     conversation_history.append({"role": "model", "parts": [gemini_response]})

#     # 5. Convert to speech
#     tts = gTTS(text=gemini_response, lang="en")
#     output_path = os.path.join(temp_dir, f"response_{uuid.uuid4()}.mp3")
#     tts.save(output_path)

#     # 6. Return response MP3 + text
#     return FileResponse(output_path, media_type="audio/mpeg", filename="response.mp3")

