
import time

from google import genai
from google.genai import errors, types

from config import (
    GEMINI_API_KEY,
    GEMINI_MODEL,
    GEMINI_TIMEOUT_SECONDS
)
from core.errors import MissingApiKeyError, NoReplyError
from core.personality import SYSTEM_PROMPT


# Temporary server-side errors that are worth another attempt.
# Timeouts are not retried, so the user never waits through several.
RETRY_CODES = {429, 500, 502, 503}
RETRY_DELAYS = (1, 2)


class JarvisBrain:

    def __init__(self):
        if not GEMINI_API_KEY:
            raise MissingApiKeyError("Gemini API key is missing.")

        self.client = genai.Client(
            api_key=GEMINI_API_KEY,
            http_options=types.HttpOptions(
                timeout=int(GEMINI_TIMEOUT_SECONDS * 1000)
            )
        )

        self.model = GEMINI_MODEL

    def ask(self, message, history=None, model=None):

        contents = [
            types.Content(
                role="model" if role == "assistant" else "user",
                parts=[types.Part(text=content)]
            )
            for role, content in [*(history or []), ("user", message)]
        ]

        response = self._generate(model or self.model, contents)

        text = (response.text or "").strip()

        if not text:
            raise NoReplyError(self._no_reply_reason(response))

        return text

    def _generate(self, model, contents):

        for delay in (*RETRY_DELAYS, None):

            try:
                return self.client.models.generate_content(
                    model=model,
                    contents=contents,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_PROMPT
                    )
                )

            except errors.APIError as error:

                if delay is None or error.code not in RETRY_CODES:
                    raise

                time.sleep(delay)

    @staticmethod
    def _no_reply_reason(response):

        feedback = response.prompt_feedback

        if feedback and feedback.block_reason:
            return f"Prompt blocked: {feedback.block_reason}"

        if response.candidates:
            return (
                "Empty reply, finish reason: "
                f"{response.candidates[0].finish_reason}"
            )

        return "Empty reply."
