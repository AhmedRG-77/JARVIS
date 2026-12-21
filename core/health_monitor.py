
import time


class HealthMonitor:

    def __init__(self, model_router):
        self.model_router = model_router

    def get_provider_status(self, name):

        if name not in self.model_router.providers:
            return "Unknown"

        stats = self.model_router.performance[name]

        current_time = time.monotonic()

        # Check cooldown
        if stats["next_retry_time"] > current_time:
            return "Offline"

        success_count = stats["success_count"]
        failure_count = stats["failure_count"]

        total_requests = success_count + failure_count

        # No performance history
        if total_requests == 0:
            return "Unknown"

        failure_rate = failure_count / total_requests

        if failure_rate >= 0.5:
            return "Offline"

        if failure_rate >= 0.2:
            return "Degraded"

        return "Healthy"

    def get_provider_report(self):

        report = {}

        for name, stats in self.model_router.performance.items():

            status = self.get_provider_status(name)

            current_time = time.monotonic()

            remaining_cooldown = max(
                0,
                stats["next_retry_time"] - current_time
            )

            report[name] = {
                "status": status,
                "success_count": stats["success_count"],
                "failure_count": stats["failure_count"],
                "average_response_time": (
                    stats["average_response_time"]
                ),
                "cooldown_remaining": remaining_cooldown
            }

        return report

    def display_report(self):

        report = self.get_provider_report()

        print("\n" + "=" * 50)
        print("       J.A.R.V.I.S HEALTH MONITOR")
        print("=" * 50)

        if not report:
            print("\nNo providers registered.")
            return

        for name, stats in report.items():

            print(f"\nProvider: {name}")
            print(f"Status: {stats['status']}")
            print(f"Success: {stats['success_count']}")
            print(f"Failures: {stats['failure_count']}")

            print(
                "Average response time: "
                f"{stats['average_response_time']:.4f} seconds"
            )

            print(
                "Cooldown remaining: "
                f"{stats['cooldown_remaining']:.2f} seconds"
            )

        print("\n" + "=" * 50)


