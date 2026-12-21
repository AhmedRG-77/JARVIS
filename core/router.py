
from core.brain import JarvisBrain
from core.model_router import ModelRouter
from core.providers import GeminiProvider, TestProvider
from core.health_monitor import HealthMonitor
from core.logger import get_logger
from database.memory import MemoryManager


logger = get_logger("JarvisRouter")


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
            "Backup AI",
            TestProvider("Backup AI"),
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

            self.memory.save_message("user", command)

            history = self.memory.get_recent_messages(limit=10)

            previous_history = history[:-1]

            response = self.model_router.ask(
                command,
                previous_history
            )

            self.memory.save_message("assistant", response)

            return response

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
