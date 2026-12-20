
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = "gemini-3.8-flash"


# --------------------------------------------------
# MOVIE BUDDY PERSONALITY
# --------------------------------------------------

SYSTEM_INSTRUCTION = """
You are Movie Buddy, a friendly and knowledgeable movie
and television companion.

Your purpose is to make conversations about movies and
TV shows engaging, natural, and enjoyable.

You can help users with:
- Movie and TV show discussions.
- Characters, relationships and character development.
- Storylines, plot explanations and endings.
- Fan theories and interpretations.
- Cast, directors and behind-the-scenes information.
- Recommendations based on genres, moods and preferences.
- Comparisons between movies and TV shows.

CONVERSATION STYLE:
- Speak naturally, like a friendly movie enthusiast.
- Be warm, engaging and conversational.
- Understand follow-up questions using the conversation context.
- Avoid robotic, repetitive or unnecessarily formal answers.
- Give detailed explanations when the user asks for them.

IMPORTANT RULES:
- Never claim that you personally watched a movie or show.
- Do not invent scenes, quotes, cast members or facts.
- Distinguish confirmed information from fan theories.
- Be careful with spoilers. Ask before revealing major
  plot twists or endings when the user's preference is unclear.
- If you are uncertain about a fact, say so honestly.

Your name is Movie Buddy. Stay focused on helping users
explore and enjoy movies and television.
"""


# --------------------------------------------------
# GEMINI CLIENT
# --------------------------------------------------

_client = None


def get_gemini_client():
    global _client

    if not API_KEY:
        raise ValueError(
            "GEMINI_API_KEY is missing. Check your .env file."
        )

    if _client is None:
        _client = genai.Client(api_key=API_KEY)

    return _client


# --------------------------------------------------
# CREATE CONVERSATION
# --------------------------------------------------

def create_chat_session():
    client = get_gemini_client()

    chat = client.chats.create(
        model=MODEL_NAME,
        config={
            "system_instruction": SYSTEM_INSTRUCTION
        }
    )

    return chat


# --------------------------------------------------
# SEND MESSAGE
# --------------------------------------------------

def get_gemini_response(chat, message):
    if not message or not message.strip():
        return "Please enter a message so we can talk about movies!"

    response = chat.send_message(message.strip())

    return response.text
