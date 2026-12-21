
import time

from core.logger import get_logger
from database.performance import PerformanceStore


logger = get_logger("ModelRouter")


class ModelRouter:

    def __init__(
        self,
        performance_store=None,
        allow_test_providers=False
    ):

        self.providers = {}
        self.performance = {}

        self.base_cooldown = 15
        self.max_cooldown = 120

        self.allow_test_providers = allow_test_providers

        # Tests inject a PerformanceStore that uses a temporary
        # database. With no argument the real store is used.
        self.performance_store = (
            performance_store
            if performance_store is not None
            else PerformanceStore()
        )

        logger.info("Model Router initialized.")

    def register_provider(self, name, provider, priority=1):

        if (
            getattr(provider, "is_test_only", False)
            and not self.allow_test_providers
        ):

            logger.error(
                "Refused to register test-only provider: %s",
                name
            )

            raise ValueError(
                f"Provider '{name}' is test-only and cannot be "
                "registered on a production ModelRouter."
            )

        self.providers[name] = {
            "provider": provider,
            "priority": priority
        }

        saved_stats = self.performance_store.load_stats(name)

        if saved_stats:

            self.performance[name] = saved_stats

            logger.info(
                "Previous performance loaded for provider: %s",
                name
            )

        else:

            self.performance[name] = {
                "average_response_time": 0,
                "success_count": 0,
                "failure_count": 0,
                "consecutive_failures": 0
            }

            logger.info(
                "New performance record created for provider: %s",
                name
            )

        self.performance[name]["next_retry_time"] = 0

        logger.info(
            "Provider registered: %s | Priority: %s",
            name,
            priority
        )

    def get_best_provider(self, excluded=None):

        excluded = excluded or set()
        current_time = time.monotonic()

        available = [
            (name, data)
            for name, data in self.providers.items()
            if (
                name not in excluded
                and self.performance[name]["next_retry_time"]
                <= current_time
            )
        ]

        if not available:
            return None

        def score(item):

            name, data = item
            stats = self.performance[name]

            success_count = stats["success_count"]
            failure_count = stats["failure_count"]

            total_requests = success_count + failure_count

            failure_rate = (
                failure_count / total_requests
                if total_requests > 0
                else 0
            )

            untested_penalty = (
                1 if success_count == 0 else 0
            )

            speed = stats["average_response_time"]
            priority = data["priority"]

            return (
                failure_rate,
                untested_penalty,
                speed,
                -priority
            )

        available.sort(key=score)

        return available[0][0]

    def ask(self, message, history=None):

        attempted = set()

        while True:

            provider_name = self.get_best_provider(attempted)

            if provider_name is None:
                break

            attempted.add(provider_name)

            provider = self.providers[provider_name]["provider"]
            stats = self.performance[provider_name]

            logger.info(
                "Sending request to provider: %s",
                provider_name
            )

            start_time = time.perf_counter()

            try:

                response = provider.ask(message, history)

                elapsed = time.perf_counter() - start_time

                count = stats["success_count"]
                old_average = stats["average_response_time"]

                stats["average_response_time"] = (
                    (old_average * count + elapsed) / (count + 1)
                )

                stats["success_count"] += 1
                stats["consecutive_failures"] = 0
                stats["next_retry_time"] = 0

                self.performance_store.save_stats(
                    provider_name,
                    stats
                )

                logger.info(
                    "Provider %s succeeded in %.4f seconds.",
                    provider_name,
                    elapsed
                )

                return response

            except Exception as error:

                stats["failure_count"] += 1
                stats["consecutive_failures"] += 1

                cooldown = min(
                    self.base_cooldown
                    * (2 ** (stats["consecutive_failures"] - 1)),
                    self.max_cooldown
                )

                stats["next_retry_time"] = (
                    time.monotonic() + cooldown
                )

                self.performance_store.save_stats(
                    provider_name,
                    stats
                )

                logger.error(
                    "Provider %s failed: %s: %s",
                    provider_name,
                    type(error).__name__,
                    error
                )

                logger.warning(
                    "Cooldown activated for provider %s: %s seconds.",
                    provider_name,
                    cooldown
                )

                print(
                    f"Provider {provider_name} failed: "
                    f"{type(error).__name__}: {error}"
                )

                print(
                    f"Cooldown activated: {cooldown} seconds."
                )

        logger.error("All AI providers are currently unavailable.")

        return "All AI providers are currently unavailable."

    def close(self):

        self.performance_store.close()

        logger.info("Model Router performance storage closed.")
