# call_scheduler.py

import json
import time
import random
import threading
from datetime import datetime
from twilio.rest import Client
from dotenv import load_dotenv
import os

load_dotenv()

# Twilio credentials from .env
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_PHONE_NUMBER = os.getenv("TWILIO_PHONE_NUMBER")  # Your Twilio virtual number
CALL_WEBHOOK_URL = os.getenv("CALL_WEBHOOK_URL")  # Your FastAPI endpoint for /twilio/voice

# Twilio client
client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)

# Read phone numbers from a JSON file
def load_phonebook(file_path: str) -> list:
    with open(file_path, "r") as f:
        return json.load(f)["numbers"]

# Schedule & trigger a call
def make_outbound_call(to_number: str):
    try:
        print(f"[CALLING] Dialing {to_number} ...")

        call = client.calls.create(
            to=to_number,
            from_=TWILIO_PHONE_NUMBER,
            url=CALL_WEBHOOK_URL,
            method="POST"
        )

        print(f"[CALL STARTED] SID: {call.sid}")
    except Exception as e:
        print(f"[ERROR] Failed to call {to_number}: {e}")

# Launch outbound call campaign
def start_batch_calls(phonebook_file: str, campaign_id: str):
    try:
        phone_numbers = load_phonebook(phonebook_file)

        print(f"[CAMPAIGN] Starting campaign {campaign_id} with {len(phone_numbers)} numbers")
        for idx, number in enumerate(phone_numbers):
            print(f"[CALL {idx+1}/{len(phone_numbers)}] Calling {number}")
            make_outbound_call(number)
            if idx < len(phone_numbers) - 1:
                time.sleep(10 + random.randint(1, 5))  # Delay to avoid spam
    except Exception as e:
        print(f"[ERROR] Campaign {campaign_id} failed: {e}")

# (Optional) Run campaign as background thread
def launch_campaign_background():
    thread = threading.Thread(target=start_batch_calls)
    thread.start()
