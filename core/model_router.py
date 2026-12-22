
import time

from core.errors import NoReplyError, ProvidersUnavailableError
from core.logger import get_logger
from database.performance import PerformanceStore


logger = get_logger("ModelRouter")


# ---------------------------------------------------------------------
# Recent-performance scoring
#
# Provider health is judged by a recent failure score between 0 and 1,
# not by lifetime success/failure counts:
#
#   * every failure raises the score and every success lowers it
#   * the score also halves every DECAY_HALF_LIFE seconds, even when the
#     provider is not being used, so a provider that failed in the past
#     can always earn its place back
#
# Provider selection order:
#   1. health tier (score below DEGRADED_THRESHOLD beats degraded)
#   2. priority (higher first)
#   3. average response time (faster first)
# A degraded provider is only ranked lower. It is still selected when
# no healthy provider is available and it is not in cooldown.
#
# IMPORTANT: the recent failure score and the active consecutive-failure
# counter live in memory only. Restarting J.A.R.V.I.S resets both.
# The lifetime counters (success_count, failure_count) and
# average_response_time are still saved in SQLite and shown in reports.
# The lifetime counters no longer affect provider selection or health
# status, and average_response_time is only used as the last tie-break
# between otherwise equal providers.
#
# The SQLite table keeps its consecutive_failures column so existing
# databases stay compatible, but it is never used to store the active
# counter: _save_stats() always writes 0 there, and register_provider()
# ignores whatever an older version left in it.
# ---------------------------------------------------------------------

FAILURE_ALPHA = 0.3
DECAY_HALF_LIFE = 300
DEGRADED_THRESHOLD = 0.4


class ModelRouter:

    def __init__(
        self,
        performance_store=None,
        allow_test_providers=False,
        clock=time.monotonic
    ):

        self.providers = {}
        self.performance = {}

        self.base_cooldown = 15
        self.max_cooldown = 120

        self.failure_alpha = FAILURE_ALPHA
        self.decay_half_life = DECAY_HALF_LIFE
        self.degraded_threshold = DEGRADED_THRESHOLD

        self.allow_test_providers = allow_test_providers

        # Tests pass a fake clock so time-based behavior is deterministic.
        self.clock = clock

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

        stats = self.performance[name]

        # Recent state is memory-only: every session starts clean, even
        # if the previous session ended while the provider was failing.
        stats["consecutive_failures"] = 0
        stats["next_retry_time"] = 0
        stats["last_error"] = None
        stats["failure_score"] = 0.0
        stats["score_updated_at"] = self.clock()

        logger.info(
            "Provider registered: %s | Priority: %s",
            name,
            priority
        )

    def _save_stats(self, name, stats):

        # Persist only the lifetime values. The active consecutive-failure
        # counter is memory-only, so the compatibility column always gets 0.
        self.performance_store.save_stats(
            name,
            {
                "average_response_time": stats["average_response_time"],
                "success_count": stats["success_count"],
                "failure_count": stats["failure_count"],
                "consecutive_failures": 0
            }
        )

    def _decayed_score(self, stats, now):

        elapsed = max(0, now - stats["score_updated_at"])

        return stats["failure_score"] * 0.5 ** (
            elapsed / self.decay_half_life
        )

    def _record_outcome(self, stats, failed, now):

        decayed = self._decayed_score(stats, now)
        outcome = 1.0 if failed else 0.0

        stats["failure_score"] = (
            decayed * (1 - self.failure_alpha)
            + self.failure_alpha * outcome
        )
        stats["score_updated_at"] = now

    def get_failure_score(self, name, now=None):

        now = self.clock() if now is None else now

        return self._decayed_score(self.performance[name], now)

    def get_cooldown_remaining(self, name, now=None):

        now = self.clock() if now is None else now

        return max(
            0,
            self.performance[name]["next_retry_time"] - now
        )

    def get_provider_state(self, name):

        # Single source of truth for health. HealthMonitor reads this,
        # so provider selection and health reports cannot disagree.

        if name not in self.providers:
            return "Unknown"

        stats = self.performance[name]
        now = self.clock()

        if self.get_cooldown_remaining(name, now) > 0:
            return "Offline"

        total_requests = (
            stats["success_count"] + stats["failure_count"]
        )

        if total_requests == 0:
            return "Unknown"

        if self.get_failure_score(name, now) >= self.degraded_threshold:
            return "Degraded"

        return "Healthy"

    def get_best_provider(self, excluded=None):

        excluded = excluded or set()
        now = self.clock()

        available = [
            (name, data)
            for name, data in self.providers.items()
            if (
                name not in excluded
                and self.performance[name]["next_retry_time"]
                <= now
            )
        ]

        if not available:
            return None

        def score(item):

            name, data = item
            stats = self.performance[name]

            degraded = (
                self.get_failure_score(name, now)
                >= self.degraded_threshold
            )

            return (
                1 if degraded else 0,
                -data["priority"],
                stats["average_response_time"]
            )

        available.sort(key=score)

        return available[0][0]

    def ask(self, message, history=None):

        try:
            return self.request(message, history)

        except ProvidersUnavailableError as error:
            return str(error)

    def _unavailable_error(self, no_reply):

        # A provider that answered without text is working, so that is
        # the useful thing to report, and there is nothing to wait for.
        if no_reply is not None:
            return ProvidersUnavailableError(no_reply)

        if not self.providers:
            return ProvidersUnavailableError()

        preferred = max(
            self.providers,
            key=lambda name: self.providers[name]["priority"]
        )

        return ProvidersUnavailableError(
            self.performance[preferred]["last_error"],
            min(
                self.get_cooldown_remaining(name)
                for name in self.providers
            )
        )

    def request(self, message, history=None):
        """Like ask(), but raises ProvidersUnavailableError on failure."""

        attempted = set()
        no_reply = None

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
                stats["last_error"] = None

                self._record_outcome(stats, False, self.clock())

                self._save_stats(provider_name, stats)

                logger.info(
                    "Provider %s succeeded in %.4f seconds.",
                    provider_name,
                    elapsed
                )

                return response

            except NoReplyError as error:

                no_reply = no_reply or error

                logger.warning(
                    "Provider %s returned no text: %s",
                    provider_name,
                    error
                )

            except Exception as error:

                stats["last_error"] = error

                now = self.clock()

                stats["failure_count"] += 1
                stats["consecutive_failures"] += 1

                cooldown = min(
                    self.base_cooldown
                    * (2 ** (stats["consecutive_failures"] - 1)),
                    self.max_cooldown
                )

                stats["next_retry_time"] = now + cooldown

                self._record_outcome(stats, True, now)

                self._save_stats(provider_name, stats)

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

        raise self._unavailable_error(no_reply)

    def close(self):

        self.performance_store.close()

        logger.info("Model Router performance storage closed.")
