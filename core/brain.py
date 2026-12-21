
from google import genai
from google.genai import types

from config import GEMINI_API_KEY
from core.personality import SYSTEM_PROMPT


class JarvisBrain:

    def __init__(self):
        if not GEMINI_API_KEY:
            raise ValueError("Gemini API key is missing.")

        self.client = genai.Client(
            api_key=GEMINI_API_KEY
        )

        self.model = "gemini-3.8-flash"

    def ask(self, message, history=None):

        conversation_context = ""

        if history:
            conversation_context = (
                "Previous conversation:\n"
                + "\n".join(
                    f"{role}: {content}"
                    for role, content in history
                )
                + "\n\n"
            )

        prompt = (
            conversation_context
            + f"Current user message: {message}"
        )

        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT
            )
        )

        return response.text
