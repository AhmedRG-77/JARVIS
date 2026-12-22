import unittest

from core.health_monitor import HealthMonitor
from core.tests.router_case import RouterTestCase


UNAVAILABLE = "All AI providers are currently unavailable."


class HealthStatusTests(RouterTestCase):

    def setUp(self):

        super().setUp()

        self.monitor = HealthMonitor(self.router)

    def test_provider_without_history_is_unknown(self):

        self.add("A", priority=10)

        self.assertEqual(self.monitor.get_provider_status("A"), "Unknown")

    def test_unregistered_provider_is_unknown(self):

        self.assertEqual(
            self.monitor.get_provider_status("Nobody"), "Unknown"
        )

    def test_old_lifetime_failures_do_not_mean_offline(self):

        # 8 failures out of 10 requests in a previous session.
        # The old rule reported this provider as Offline forever.
        self.store.save_stats("A", {
            "average_response_time": 0.5,
            "success_count": 2,
            "failure_count": 8,
            "consecutive_failures": 0
        })

        self.add("A", priority=10)

        self.assertEqual(self.monitor.get_provider_status("A"), "Healthy")

    def test_cooldown_means_offline_and_then_it_ends(self):

        a = self.add("A", priority=10)
        a.fail = True

        self.assertEqual(self.router.ask("hi"), UNAVAILABLE)

        report = self.monitor.get_provider_report()
        self.assertEqual(report["A"]["status"], "Offline")
        self.assertEqual(report["A"]["cooldown_remaining"], 15)

        self.clock.advance(16)

        report = self.monitor.get_provider_report()
        self.assertEqual(report["A"]["status"], "Healthy")
        self.assertEqual(report["A"]["cooldown_remaining"], 0)

    def test_provider_is_never_stuck_offline_or_degraded(self):

        a = self.add("A", priority=10)
        a.fail = True

        # t=0 and t=16: two failures in a row.
        self.router.ask("hi")
        self.assertEqual(self.monitor.get_provider_status("A"), "Offline")

        self.clock.advance(16)
        self.router.ask("hi")
        self.assertEqual(self.monitor.get_provider_status("A"), "Offline")

        # t=47: cooldown is over but the recent failures still count.
        self.clock.advance(31)
        self.assertEqual(self.monitor.get_provider_status("A"), "Degraded")

        # t=130: the score has decayed below the threshold.
        self.clock.advance(83)
        self.assertEqual(self.monitor.get_provider_status("A"), "Healthy")

        # Even much later, with the provider never used again.
        self.clock.advance(10_000)
        self.assertEqual(self.monitor.get_provider_status("A"), "Healthy")
        self.assertLess(self.router.get_failure_score("A"), 0.001)

    def test_report_has_the_expected_fields_and_matches_the_router(self):

        a = self.add("A", priority=10)
        a.fail = True
        self.router.ask("hi")

        report = self.monitor.get_provider_report()["A"]

        self.assertEqual(
            set(report),
            {
                "status",
                "success_count",
                "failure_count",
                "average_response_time",
                "cooldown_remaining",
                "recent_failure_score"
            }
        )

        self.assertEqual(
            report["status"], self.router.get_provider_state("A")
        )
        self.assertEqual(
            report["recent_failure_score"],
            self.router.get_failure_score("A")
        )
        self.assertEqual(report["failure_count"], 1)

    def test_monitor_and_selection_agree_about_a_degraded_provider(self):

        self.add("A", priority=10)
        self.add("B", priority=5)

        # Give both providers some history so neither is "Unknown".
        self.router.performance["A"]["failure_count"] = 2
        self.router.performance["B"]["success_count"] = 5

        self.make_degraded("A")

        self.assertEqual(self.monitor.get_provider_status("A"), "Degraded")
        self.assertEqual(self.monitor.get_provider_status("B"), "Healthy")
        self.assertEqual(self.router.get_best_provider(), "B")

    def test_display_report_shows_status_and_recent_score(self):

        a = self.add("A", priority=10)
        a.fail = True
        self.router.ask("hi")
        self.clock.advance(16)

        self.monitor.display_report()

        printed = self.output.getvalue()

        self.assertIn("Provider: A", printed)
        self.assertIn("Status: Healthy", printed)
        self.assertIn("Recent failure score: 0.29", printed)

    def test_display_report_with_no_providers(self):

        self.monitor.display_report()

        self.assertIn(
            "No providers registered.", self.output.getvalue()
        )


if __name__ == "__main__":
    unittest.main()
