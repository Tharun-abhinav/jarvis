"""
main.py — Jarvis FastAPI backend, Weekend 1
The webhook Twilio calls when you send a WhatsApp message.
"""

from fastapi import FastAPI, Form, Request
from fastapi.responses import PlainTextResponse
import os
from dotenv import load_dotenv

from backend.claude_client import get_jarvis_reply
from backend.twilio_client import send_whatsapp_message

load_dotenv()

app = FastAPI(title="Jarvis Backend")

MY_NUMBER = os.getenv("MY_WHATSAPP_NUMBER")


@app.get("/")
def health_check():
    """Quick sanity check — hit this in your browser to confirm the server is up."""
    return {"status": "Jarvis is alive"}


@app.post("/webhook/whatsapp")
async def whatsapp_webhook(
    From: str = Form(...),      # Twilio sends sender's number here
    Body: str = Form(...),      # The actual message text
):
    """
    Twilio calls this endpoint every time you send a WhatsApp message to the sandbox.

    Why Form(...) instead of JSON?
    Twilio sends webhook data as form-encoded, not JSON.
    FastAPI's Form() tells it to parse the body that way.
    """

    print(f"[Jarvis] Incoming from {From}: {Body}")

    # Security: only respond to your own number
    # Remove this check temporarily if you're testing and it's blocking you
    if From != MY_NUMBER:
        print(f"[Jarvis] Ignoring message from unknown number: {From}")
        return PlainTextResponse("Unauthorized", status_code=403)

    # Get Jarvis's reply from Claude
    reply = await get_jarvis_reply(user_message=Body)

    # Send it back via WhatsApp
    send_whatsapp_message(to=From, body=reply)

    # Twilio expects a 200 OK — we return empty TwiML (no double-reply)
    return PlainTextResponse("", status_code=200)
