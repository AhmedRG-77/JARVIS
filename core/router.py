
import re

from config import GEMINI_FALLBACK_MODEL
from core.brain import JarvisBrain
from core.errors import ProvidersUnavailableError, describe_failure
from core.model_router import ModelRouter
from core.providers import GeminiProvider
from core.health_monitor import HealthMonitor
from core.logger import get_logger
from database.memory import MemoryManager


logger = get_logger("JarvisRouter")

# Older versions saved this as if it were a reply.
LEGACY_ERROR_REPLY = "All AI providers are currently unavailable."


def completed_turns(messages):
    """Keep only questions that got a real reply, as user/assistant pairs."""

    turns = []

    for question, reply in zip(messages, messages[1:]):

        if (
            question[0] == "user"
            and reply[0] == "assistant"
            and reply[1] != LEGACY_ERROR_REPLY
        ):
            turns += [question, reply]

    return turns


class JarvisRouter:

    def __init__(self):

        logger.info("Initializing J.A.R.V.I.S components.")

        self.brain = JarvisBrain()
        self.memory = MemoryManager()

        self.model_router = ModelRouter()

        self.model_router.register_provider(
            "Gemini AI",
            GeminiProvider(self.brain),
            priority=10
        )

        self.model_router.register_provider(
            "Gemini Fallback",
            GeminiProvider(self.brain, model=GEMINI_FALLBACK_MODEL),
            priority=5
        )

        self.health_monitor = HealthMonitor(
            self.model_router
        )

        logger.info("J.A.R.V.I.S components initialized successfully.")

    def get_health_report(self):

        report = self.health_monitor.get_provider_report()

        if not report:
            return "No AI providers are registered."

        status_translation = {
            "Healthy": "سليم",
            "Degraded": "أداؤه منخفض",
            "Offline": "غير متاح",
            "Unknown": "غير معروف"
        }

        lines = [
            "========== J.A.R.V.I.S HEALTH REPORT =========="
        ]

        for name, stats in report.items():

            status = stats["status"]
            arabic_status = status_translation.get(
                status,
                status
            )

            lines.append(f"\nProvider: {name}")
            lines.append(f"Status: {status} ({arabic_status})")
            lines.append(f"Success: {stats['success_count']}")
            lines.append(f"Failures: {stats['failure_count']}")

            lines.append(
                "Average response time: "
                f"{stats['average_response_time']:.4f} seconds"
            )

            lines.append(
                "Cooldown remaining: "
                f"{stats['cooldown_remaining']:.2f} seconds"
            )

            lines.append(
                "Recent failure score: "
                f"{stats['recent_failure_score']:.2f}"
            )

        lines.append(
            "\n=============================================="
        )

        return "\n".join(lines)

    def process(self, command):

        if not command.strip():
            return "Please enter a message."

        health_commands = {
            "health",
            "status",
            "/health",
            "حالة النظام",
            "حالة المزودات"
        }

        if command.strip().lower() in health_commands:
            logger.info("Health report requested.")
            return self.get_health_report()

        try:

            history = completed_turns(
                self.memory.get_recent_messages(limit=10)
            )

            response = self.model_router.request(command, history)

            # Saved only after a real reply, so failures never become
            # part of the conversation sent to the model.
            self.memory.save_message("user", command)
            self.memory.save_message("assistant", response)

            return response

        except ProvidersUnavailableError as error:

            return describe_failure(
                error,
                arabic=bool(re.search(r"[\u0600-\u06FF]", command))
            )

        except Exception:

            logger.exception(
                "An unexpected error occurred while processing a command."
            )

            return "I'm sorry. Something went wrong."

    def close(self):

        logger.info("Closing J.A.R.V.I.S components.")

        try:
            self.model_router.close()

        finally:
            self.memory.close()

        logger.info("J.A.R.V.I.S components closed.")
