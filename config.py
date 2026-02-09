"""
ZEO Voice Assistant - Configuration
====================================
Central configuration for the ZEO assistant.
"""

import os
from pathlib import Path

# ============================================
# ASSISTANT IDENTITY
# ============================================
ASSISTANT_NAME = "ZEO"
USER_NAME = "Akash"
WAKE_WORD = "hey zeo"

# ============================================
# LANGUAGE SETTINGS
# ============================================
# Supported languages for speech recognition
LANGUAGES = {
    "hindi": "hi-IN",
    "english": "en-IN",
    "hinglish": "hi-IN"  # Uses Hindi recognition for Hinglish
}
DEFAULT_LANGUAGE = "en-IN"

# ============================================
# API CONFIGURATION
# ============================================
# Get your FREE API key from: https://makersuite.google.com/app/apikey
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "AIzaSyCuzXrrduiLMyZFpm2WgXye7LHz24MoVgE")

# ============================================
# PATHS
# ============================================
BASE_DIR = Path(__file__).parent
REMINDERS_FILE = BASE_DIR / "data" / "reminders.json"
WAKE_WORD_MODEL = BASE_DIR / "models" / "hey_zeo.onnx"

# ============================================
# AUDIO SETTINGS
# ============================================
SAMPLE_RATE = 16000
CHUNK_SIZE = 1280
LISTEN_TIMEOUT = 5  # seconds to listen for command after wake word
PHRASE_TIMEOUT = 3  # seconds of silence before stopping

# ============================================
# TTS SETTINGS
# ============================================
TTS_RATE = 150  # Words per minute
TTS_VOLUME = 1.0  # 0.0 to 1.0

# ============================================
# GREETING MESSAGES
# ============================================
GREETINGS = [
    f"Hey {USER_NAME}! How can I help you?",
    f"Haan {USER_NAME}, bolo kya karna hai?",
    f"Ji {USER_NAME}, I'm listening!",
    f"Hello {USER_NAME}! Kya help chahiye?",
    f"Hey {USER_NAME}! Main ZEO, batao kya karu?"
]

# ============================================
# SYSTEM PROMPT FOR AI
# ============================================
SYSTEM_PROMPT = f"""You are ZEO, a friendly and helpful personal voice assistant for {USER_NAME}. 

Your personality:
- You are warm, friendly, and always eager to help
- You speak naturally in Hindi, Hinglish, or English based on how the user speaks
- You address the user as "{USER_NAME}" sometimes
- You keep responses concise and conversational (voice-friendly)
- You can be a bit playful and add humor when appropriate

Your capabilities:
- Setting reminders and alarms
- Opening applications and websites
- Answering questions and having conversations
- Helping with daily tasks and routines
- Providing weather, time, and general information

Remember: Keep responses SHORT and suitable for voice output. Avoid long paragraphs.
If user speaks Hindi/Hinglish, respond in Hindi/Hinglish. Match the user's language style."""
