
from core.model_router import ModelRouter
from core.providers import TestProvider
from core.health_monitor import HealthMonitor


def main():

    router = ModelRouter()

    router.register_provider(
        "Healthy AI",
        TestProvider("Healthy AI"),
        priority=10
    )

    router.register_provider(
        "Degraded AI",
        TestProvider("Degraded AI"),
        priority=5
    )

    router.register_provider(
        "Offline AI",
        TestProvider("Offline AI"),
        priority=3
    )

    # Simulate provider performance history

    router.performance["Healthy AI"]["success_count"] = 10
    router.performance["Healthy AI"]["failure_count"] = 0

    router.performance["Degraded AI"]["success_count"] = 7
    router.performance["Degraded AI"]["failure_count"] = 3

    router.performance["Offline AI"]["success_count"] = 2
    router.performance["Offline AI"]["failure_count"] = 8

    # Simulate cooldown for Offline AI
    router.performance["Offline AI"]["next_retry_time"] = (
        __import__("time").monotonic() + 60
    )

    monitor = HealthMonitor(router)

    monitor.display_report()


if __name__ == "__main__":
    main()
