
from core.model_router import ModelRouter
from core.providers import BaseProvider, TestProvider


class FailingProvider(BaseProvider):

    def ask(self, message, history=None):
        raise ConnectionError("Simulated provider failure.")


def main():

    router = ModelRouter()

    router.register_provider(
        "Primary AI",
        FailingProvider(),
        priority=10
    )

    router.register_provider(
        "Backup AI",
        TestProvider("Backup AI"),
        priority=5
    )

    print("=" * 45)
    print("       J.A.R.V.I.S RECOVERY TEST")
    print("=" * 45)

    print("\nFirst request:")

    response = router.ask("Hello JARVIS!")
    print("Response:", response)

    # Simulate cooldown ending
    router.performance["Primary AI"]["next_retry_time"] = 0

    # Simulate provider recovery
    router.providers["Primary AI"]["provider"] = TestProvider(
        "Recovered Primary AI"
    )

    print("\nSecond request after recovery:")

    response = router.ask("Are you back?")
    print("Response:", response)

    print("\nPerformance report:")

    for name, stats in router.performance.items():

        print(f"\n{name}:")
        print(f"Success: {stats['success_count']}")
        print(f"Failures: {stats['failure_count']}")
        print(
            f"Average time: "
            f"{stats['average_response_time']:.4f} seconds"
        )


if __name__ == "__main__":
    main()
