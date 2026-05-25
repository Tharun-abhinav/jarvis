"""
twilio_client.py — Send WhatsApp messages via Twilio

Kept deliberately simple. Weekend 3 will use this same function
to send proactive outreach (morning check-ins, escalations).
"""

from twilio.rest import Client
import os
from dotenv import load_dotenv

load_dotenv()

# Initialize once at module load — not on every message
twilio_client = Client(
    os.getenv("TWILIO_ACCOUNT_SID"),
    os.getenv("TWILIO_AUTH_TOKEN")
)

FROM_NUMBER = os.getenv("TWILIO_WHATSAPP_FROM")  # whatsapp:+14155238886


def send_whatsapp_message(to: str, body: str) -> None:
    """
    Send a WhatsApp message via Twilio.

    Args:
        to: Recipient's WhatsApp number, e.g. "whatsapp:+1XXXXXXXXXX"
        body: Message text

    Why a standalone function and not a class?
    We only need one operation right now. A class would be over-engineering.
    If we add MMS, templates, or status callbacks later, we'll refactor then.
    """

    try:
        message = twilio_client.messages.create(
            from_=FROM_NUMBER,
            to=to,
            body=body
        )
        print(f"[Twilio] Message sent. SID: {message.sid}")

    except Exception as e:
        # Log but don't raise — a failed send shouldn't crash the webhook handler
        print(f"[Twilio] Failed to send message: {e}")
        raise  # Re-raise so main.py can handle it if needed
