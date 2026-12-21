
from core.model_router import ModelRouter
from core.providers import BaseProvider


class FastProvider(BaseProvider):

    def ask(self, message, history=None):
        return "Fast and stable response."


class SlowProvider(BaseProvider):

    def ask(self, message, history=None):
        return "Slow response."


class UnreliableProvider(BaseProvider):

    def ask(self, message, history=None):
        raise ConnectionError("Provider is unreliable.")


def main():

    router = ModelRouter()

    router.register_provider(
        "Fast AI",
        FastProvider(),
        priority=5
    )

    router.register_provider(
        "Slow AI",
        SlowProvider(),
        priority=5
    )

    router.register_provider(
        "Unreliable AI",
        UnreliableProvider(),
        priority=10
    )

    # Simulate previous performance history
    router.performance["Fast AI"]["success_count"] = 10
    router.performance["Fast AI"]["average_response_time"] = 0.1

    router.performance["Slow AI"]["success_count"] = 10
    router.performance["Slow AI"]["average_response_time"] = 1.5

    router.performance["Unreliable AI"]["failure_count"] = 8
    router.performance["Unreliable AI"]["success_count"] = 2
    router.performance["Unreliable AI"]["average_response_time"] = 0.2

    print("=" * 45)
    print("   J.A.R.V.I.S PROVIDER SELECTION TEST")
    print("=" * 45)

    best_provider = router.get_best_provider()

    print("\nProvider evaluation:")

    for name, stats in router.performance.items():

        print(f"\n{name}:")
        print(f"Success: {stats['success_count']}")
        print(f"Failures: {stats['failure_count']}")
        print(
            f"Average response time: "
            f"{stats['average_response_time']:.2f} seconds"
        )

    print("\nBest provider selected:")
    print(best_provider)

    if best_provider == "Fast AI":
        print("\nTEST PASSED: Correct provider selected.")
    else:
        print("\nTEST FAILED: Unexpected provider selected.")


if __name__ == "__main__":
    main()
