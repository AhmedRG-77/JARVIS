import os
from dotenv import load_dotenv

load_dotenv()

APP_NAME = "J.A.R.V.I.S"

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

DEBUG = True