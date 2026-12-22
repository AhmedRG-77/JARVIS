
import math


class MissingApiKeyError(ValueError):
    """No Gemini API key was configured."""


class NoReplyError(Exception):
    """The model answered, but without any text (blocked or empty).

    This is about one message, not the provider's health, so the router
    does not put the provider in cooldown for it.
    """


class ProvidersUnavailableError(Exception):
    """No provider could answer.

    `cause` is the error from the preferred provider (None if there is
    none) and `retry_after` is how many seconds until one can be tried.
    """

    def __init__(self, cause=None, retry_after=0):

        super().__init__("All AI providers are currently unavailable.")

        self.cause = cause
        self.retry_after = retry_after


MESSAGES = {
    "key": (
        "مفتاح Gemini غير صحيح أو ليس له صلاحية. راجع GEMINI_API_KEY في ملف .env.",
        "The Gemini API key is invalid or lacks permission. "
        "Check GEMINI_API_KEY in the .env file."
    ),
    "quota": (
        "تم تجاوز حد استخدام Gemini.",
        "The Gemini usage limit was reached."
    ),
    "model": (
        "موديل Gemini المحدد غير موجود. راجع GEMINI_MODEL.",
        "The configured Gemini model was not found. Check GEMINI_MODEL."
    ),
    "server": (
        "خدمة Gemini عليها ضغط أو متعطلة مؤقتًا.",
        "The Gemini service is overloaded or temporarily down."
    ),
    "timeout": (
        "Gemini تأخر في الرد.",
        "Gemini took too long to reply."
    ),
    "network": (
        "تعذر الاتصال بـ Gemini. راجع اتصال الإنترنت.",
        "Could not connect to Gemini. Check your internet connection."
    ),
    "no_reply": (
        "الموديل لم يرجع نصًا لهذه الرسالة. جرّب إعادة صياغتها.",
        "The model returned no text for this message. Try rephrasing it."
    ),
    "unknown": (
        "حدث خطأ غير متوقع. التفاصيل في logs/jarvis.log.",
        "An unexpected error occurred. See logs/jarvis.log for details."
    )
}


def classify_error(error):

    if isinstance(error, NoReplyError):
        return "no_reply"

    code = getattr(error, "code", None)

    if code in {401, 403} or (
        code == 400 and "api key" in str(error).lower()
    ):
        return "key"

    if code == 429:
        return "quota"

    if code == 404:
        return "model"

    if code in {408, 504}:
        return "timeout"

    if isinstance(code, int) and code >= 500:
        return "server"

    # Matched by name so this module does not depend on the HTTP library.
    names = {cls.__name__ for cls in type(error).__mro__}

    if names & {"TimeoutError", "TimeoutException"}:
        return "timeout"

    if names & {"ConnectionError", "TransportError"}:
        return "network"

    return "unknown"


def describe_failure(failure, arabic=False):
    """Turn a ProvidersUnavailableError into a message for the user."""

    text = MESSAGES[classify_error(failure.cause)][0 if arabic else 1]

    seconds = math.ceil(failure.retry_after)

    if seconds > 0:
        text += (
            f" حاول مرة أخرى بعد {seconds} ثانية."
            if arabic
            else f" Try again in {seconds} seconds."
        )

    return text
