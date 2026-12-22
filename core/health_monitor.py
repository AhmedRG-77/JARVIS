
class HealthMonitor:

    def __init__(self, model_router):
        self.model_router = model_router

    def get_provider_status(self, name):

        # The router owns the health rules, so provider selection and
        # this monitor always agree.
        return self.model_router.get_provider_state(name)

    def get_provider_report(self):

        report = {}

        for name, stats in self.model_router.performance.items():

            report[name] = {
                "status": self.get_provider_status(name),
                "success_count": stats["success_count"],
                "failure_count": stats["failure_count"],
                "average_response_time": (
                    stats["average_response_time"]
                ),
                "cooldown_remaining": (
                    self.model_router.get_cooldown_remaining(name)
                ),
                "recent_failure_score": (
                    self.model_router.get_failure_score(name)
                )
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

            print(
                "Recent failure score: "
                f"{stats['recent_failure_score']:.2f}"
            )

        print("\n" + "=" * 50)
