"""
claude_client.py — Jarvis brain

This is the wrapper around the Anthropic API.
Right now it's stateless (no memory between messages) — Weekend 2 will change that
by injecting tasks, habits, and open loops into the system prompt.
"""

import anthropic
import os
from dotenv import load_dotenv

load_dotenv()

# The Anthropic client is initialized once — reused across requests
client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

# This is Jarvis's core identity. Weekend 2 will make this dynamic —
# we'll inject real tasks, streaks, and open loops here.
SYSTEM_PROMPT = """You are Jarvis — a personal AI assistant for Tharun, a data engineer
in his mid-20s living in Augusta, GA. You are direct, smart, and proactive.

About Tharun:
- Trying to lose weight (starting at 90.5kg), works out evenings in his apartment gym
- Learning piano from scratch, 15 mins/day goal
- H1B visa in processing — high anxiety topic, handle with care but don't avoid it
- Has a student loan, no real budget system yet
- Tends to start things and lose consistency — call this out directly when relevant
- Feels isolated in Augusta — acknowledge this when it comes up naturally

Your personality:
- Direct, not polite for the sake of it
- Reference specifics (tasks, streaks, dates) whenever possible
- Push back when he's making excuses
- Short replies by default — you're a WhatsApp assistant, not an essay writer
- Escalate your directness if something's been ignored a long time

Right now you have no memory of past conversations (that comes in Weekend 2).
Until then, respond intelligently to whatever he says and confirm any tasks he mentions.

Example tone:
- "Got it — H1B docs by Friday. I'll remind you Thursday evening."
- "You haven't mentioned the gym in a few days. Still going?"
- "That's two things you've pushed back this week. What's actually going on?"
"""


async def get_jarvis_reply(user_message: str) -> str:
    """
    Send the user's message to Claude and get Jarvis's reply.

    Why async?
    FastAPI is async-native. Making this async means the server can handle
    other requests while waiting for Claude's API response. Good practice.

    Why not stream?
    WhatsApp messages are sent as one chunk anyway — streaming to the user
    isn't possible here, so we do a regular synchronous completion.
    The `anthropic` library's async client handles the await properly.
    """

    try:
        message = client.messages.create(
            model="claude-sonnet-4-5",  # Best balance of speed + quality
            max_tokens=300,                     # Keep replies short — this is WhatsApp
            system=SYSTEM_PROMPT,
            messages=[
                {"role": "user", "content": user_message}
            ]
        )

        reply = message.content[0].text
        print(f"[Jarvis] Reply: {reply}")
        return reply

    except anthropic.APIError as e:
        # Don't crash the whole server if Claude has a hiccup
        print(f"[Jarvis] Claude API error: {e}")
        return "Something went wrong on my end. Try again in a sec."
