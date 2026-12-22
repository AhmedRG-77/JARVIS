import os
from dotenv import load_dotenv

load_dotenv()

APP_NAME = "J.A.R.V.I.S"

GEMINI_API_KEY = (os.getenv("GEMINI_API_KEY") or "").strip()

GEMINI_MODEL = os.getenv("GEMINI_MODEL") or "gemini-3.1-flash-lite"

# Used only when the main model cannot answer.
GEMINI_FALLBACK_MODEL = (
    os.getenv("GEMINI_FALLBACK_MODEL") or "gemini-3.5-flash-lite"
)

# Longest wait for one request before giving up on that model.
GEMINI_TIMEOUT_SECONDS = float(os.getenv("GEMINI_TIMEOUT_SECONDS") or 60)

DEBUG = True