# twilio_handler.py

from fastapi import APIRouter, Request
from fastapi.responses import PlainTextResponse
from twilio.twiml.voice_response import VoiceResponse

router = APIRouter()

def handle_incoming_call(form_data) -> dict:
    """
    Logic to handle incoming Twilio call data (triggered by /call/incoming in main.py)
    """
    from_number = form_data.get("From")
    to_number = form_data.get("To")
    call_sid = form_data.get("CallSid")

    print(f"[INCOMING CALL] From: {from_number}, To: {to_number}, CallSID: {call_sid}")

    # Optional: Perform logic like checking if this number is whitelisted, etc.
    response = {
        "status": "received",
        "from": from_number,
        "to": to_number,
        "sid": call_sid
    }
    return response

@router.post("/twilio/voice")
async def handle_twilio_call(request: Request):
    """
    Twilio webhook endpoint (called when user dials your Twilio number).
    Responds with TwiML <Connect><Stream> to stream audio to LiveKit agent.
    """
    print("[TWILIO VOICE] Twilio voice webhook triggered")

    response = VoiceResponse()
    connect = response.connect()
    stream = connect.stream(name="livekit-agent")
    stream.parameter(name="from", value="twilio")

    return PlainTextResponse(str(response), media_type="text/xml")





































# # twilio_handler.py

# from llm import get_llm_response
# from tts import generate_speech
# from utils import upload_to_fileio

# INITIAL_PROMPT = (
#     "Hi, this is Sarah from Saeedan technology. "
#     "We're a software company helping businesses automate tasks using AI chatbots, voice agents, and smart CRM systems. "
#     "Can I tell you more about what we do?"
# )

# async def handle_twilio_call(from_number, to_number, call_sid):
#     print(f"[CALL] Incoming call from {from_number}")

#     # Step 1: LLM initial pitch
#     llm_response = await get_llm_response(INITIAL_PROMPT)
    
#     # Step 2: Generate audio
#     audio_path = await generate_speech(llm_response)
    
#     # Step 3: Make it accessible to Twilio (upload to file.io temporarily)
#     public_url = await upload_to_fileio(audio_path)

#     # Step 4: Return TwiML to Twilio
#     return f"""<?xml version="1.0" encoding="UTF-8"?>
# <Response>
#     <Play>{public_url}</Play>
# </Response>"""

# async def handle_twilio_sms(from_number, to_number, body):
#     print(f"[SMS] Incoming SMS from {from_number}: {body}")
#     # Step 1: LLM response to SMS
#     llm_response = await get_llm_response(body)
#     print(f"[SMS] LLM response: {llm_response}")
#     # Step 2: Generate audio
#     audio_path = await generate_speech(llm_response)
#     audio_url = await upload_to_fileio(audio_path)
#     return f"Audio response generated: {audio_url}"
#     try:
#         # Start the batch call in the background
#         background_tasks.add_task(
#             start_batch_calls, req.phonebook_file, req.campaign_id
#         )

#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"Failed to handle SMS: {str(e)}")
#         logging.error(f"Failed to handle SMS: {str(e)}")
#         return {"message": "Failed to handle SMS"}

    
#     def handle_outgoing_call(from_number, to_number, body):
#         print(f"[CALL] Outgoing call from {from_number} to {to_number}")
#         # Step 1: LLM response to call)
#         llm_response = get_llm_response(body)
#         print(f"[CALL] LLM response: {llm_response}")
#         session_info = start_livekit_session(
#             room_name="outgoing-call-room",
#             customer_name=to_number,
#             phone_number=from_number
#         )
#         return f"Call initiated with response: {llm_response}, session info: {session_info}"
#         try:
#             # Start the batch call in the background
#             background_tasks.add_task(
#                 start_batch_calls, req.phonebook(
#                     file, req.campaign_id
#                 )
#             )
#         except Exception as e:
#             raise HTTPException(status_code=500, detail=f"Failed to handle outgoing call: {str(e)}")
#             logging.error(f"Failed to handle outgoing call: {str(e)}")
#             return {"message": "Failed to handle outgoing call"}

        
#     def sending_sms(from_number, to_number, body):
#         print(f"[SMS] Sending SMS from {from_number} to {to_number}: {body}")
#         # Step 1: LLM response to SMS
#         llm_response = get_llm_response(body)
#         print(f"[SMS] LLM response: {llm_response}")
#         # Step 2: Generate audio
#         audio_path = generate_speech(llm_response)
#         audio_url = upload_to_fileio(audio_path)
#         return f"SMS sent with response: {llm_response}, audio URL: {audio_url}"
#         try:
#             # Start the batch call in the background
#             background_tasks.add_task(
#                 start_batch_calls, req.phonebook_file, req.campaign_id
#             )
#             background_tasks.add_task(
#                 sending_sms, from_number, to_number, body
#             )

#         except Exception as e:
#             raise HTTPException(status_code=500, detail=f"Failed to send SMS: {str(e)}")
#             logging.error(f"Failed to send SMS: {str(e)}")
#             return {"message": "Failed to send SMS"}


        


    

