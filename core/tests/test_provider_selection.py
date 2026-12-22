import unittest

from core.tests.router_case import RouterTestCase


UNAVAILABLE = "All AI providers are currently unavailable."


class ProviderSelectionTests(RouterTestCase):

    def test_higher_priority_wins_with_no_history(self):

        self.add("A", priority=10)
        self.add("B", priority=5)

        self.assertEqual(self.router.get_best_provider(), "A")

    def test_single_failure_does_not_permanently_demote_provider(self):

        a = self.add("A", priority=10)
        b = self.add("B", priority=5)

        a.fail = True

        # A fails once and B covers for it.
        self.assertEqual(self.router.ask("hi"), "[B] fake reply")

        # After the cooldown, A must be chosen again.
        # The old lifetime-rate scoring would have picked B forever.
        self.clock.advance(16)
        a.fail = False

        self.assertEqual(self.router.ask("hi"), "[A] fake reply")
        self.assertEqual(a.calls, 2)
        self.assertEqual(b.calls, 1)

    def test_two_failures_demote_provider_and_time_restores_it(self):

        a = self.add("A", priority=10)
        b = self.add("B", priority=5)

        a.fail = True

        # t=0: A fails once, B answers.
        self.assertEqual(self.router.ask("hi"), "[B] fake reply")
        self.assertEqual(self.router.get_provider_state("A"), "Offline")
        self.assertAlmostEqual(
            self.router.get_failure_score("A"), 0.30, delta=0.01
        )

        # t=16: cooldown is over and one failure is not enough to demote A,
        # so A is tried again and fails again.
        self.clock.advance(16)
        self.assertEqual(self.router.ask("hi"), "[B] fake reply")
        self.assertEqual(a.calls, 2)
        self.assertAlmostEqual(
            self.router.get_failure_score("A"), 0.50, delta=0.02
        )
        self.assertEqual(self.router.get_provider_state("A"), "Offline")

        # t=47: cooldown is over, but A is degraded, so B goes first
        # and A is not tried.
        self.clock.advance(31)
        self.assertEqual(self.router.get_provider_state("A"), "Degraded")
        self.assertAlmostEqual(
            self.router.get_failure_score("A"), 0.47, delta=0.02
        )
        self.assertEqual(self.router.get_best_provider(), "B")
        self.assertEqual(self.router.ask("hi"), "[B] fake reply")
        self.assertEqual(a.calls, 2)

        # t=130: the score has decayed below the threshold, A is fixed,
        # and A is the first choice again.
        self.clock.advance(83)
        a.fail = False
        self.assertEqual(self.router.get_provider_state("A"), "Healthy")
        self.assertEqual(self.router.ask("hi"), "[A] fake reply")
        self.assertEqual(a.calls, 3)
        self.assertEqual(b.calls, 3)

    def test_priority_beats_speed_between_healthy_providers(self):

        self.add("A", priority=10)
        self.add("B", priority=5)

        self.router.performance["A"]["average_response_time"] = 1.0
        self.router.performance["B"]["average_response_time"] = 0.1

        self.assertEqual(self.router.get_best_provider(), "A")

    def test_speed_breaks_ties_between_equal_priority(self):

        self.add("A", priority=5)
        self.add("B", priority=5)

        self.router.performance["A"]["average_response_time"] = 1.0
        self.router.performance["B"]["average_response_time"] = 0.1

        self.assertEqual(self.router.get_best_provider(), "B")

    def test_degraded_provider_is_ranked_below_a_healthy_one(self):

        self.add("A", priority=10)
        b = self.add("B", priority=5)

        self.make_degraded("A")

        self.assertEqual(self.router.get_best_provider(), "B")
        self.assertEqual(self.router.ask("hi"), "[B] fake reply")
        self.assertEqual(b.calls, 1)

    def test_degraded_provider_is_selected_when_no_healthy_alternative(self):

        a = self.add("A", priority=10)
        self.add("B", priority=5)

        self.make_degraded("A")

        # The only healthy alternative is in cooldown.
        self.router.performance["B"]["next_retry_time"] = (
            self.clock() + 60
        )

        self.assertEqual(self.router.get_best_provider(), "A")
        self.assertEqual(self.router.ask("hi"), "[A] fake reply")
        self.assertEqual(a.calls, 1)

    def test_degraded_provider_is_tried_after_healthy_one_fails(self):

        a = self.add("A", priority=10)
        b = self.add("B", priority=5)

        self.make_degraded("A")
        b.fail = True

        # B goes first because it is healthy. When B fails in the same
        # request, the degraded A still gets its turn.
        self.assertEqual(self.router.ask("hi"), "[A] fake reply")
        self.assertEqual(b.calls, 1)
        self.assertEqual(a.calls, 1)

    def test_providers_in_cooldown_are_never_selected(self):

        a = self.add("A", priority=10)
        b = self.add("B", priority=5)

        for name in ("A", "B"):
            self.router.performance[name]["next_retry_time"] = (
                self.clock() + 60
            )

        self.assertIsNone(self.router.get_best_provider())
        self.assertEqual(self.router.ask("hi"), UNAVAILABLE)
        self.assertEqual(a.calls, 0)
        self.assertEqual(b.calls, 0)

        self.clock.advance(61)

        self.assertEqual(self.router.ask("hi"), "[A] fake reply")

    def test_old_lifetime_failure_history_does_not_penalize_provider(self):

        # A previous session left A with 90 failures out of 100 requests
        # and consecutive_failures=5.
        self.store.save_stats("A", {
            "average_response_time": 0.2,
            "success_count": 10,
            "failure_count": 90,
            "consecutive_failures": 5
        })

        a = self.add("A", priority=10)
        self.add("B", priority=5)

        # Lifetime counters are kept for reporting.
        self.assertEqual(self.router.performance["A"]["failure_count"], 90)

        # The history does not demote A, and the stale consecutive
        # failure counter does not inflate the first cooldown.
        self.assertEqual(self.router.get_best_provider(), "A")
        self.assertEqual(
            self.router.performance["A"]["consecutive_failures"], 0
        )

        a.fail = True
        self.assertEqual(self.router.ask("hi"), "[B] fake reply")
        self.assertEqual(self.router.get_cooldown_remaining("A"), 15)

    def test_failure_score_decays_without_the_provider_being_tried(self):

        self.add("A", priority=10)

        self.make_degraded("A", score=0.9)
        self.assertAlmostEqual(
            self.router.get_failure_score("A"), 0.9, delta=1e-9
        )

        self.clock.advance(300)
        self.assertAlmostEqual(
            self.router.get_failure_score("A"), 0.45, delta=1e-6
        )

        self.clock.advance(2700)
        self.assertLess(self.router.get_failure_score("A"), 0.001)

    def test_success_lowers_the_failure_score(self):

        a = self.add("A", priority=10)

        a.fail = True
        self.router.ask("hi")
        failed_score = self.router.get_failure_score("A")

        self.clock.advance(16)
        a.fail = False
        self.router.ask("hi")

        self.assertLess(self.router.get_failure_score("A"), failed_score)
        self.assertAlmostEqual(
            self.router.get_failure_score("A"), 0.20, delta=0.01
        )


if __name__ == "__main__":
    unittest.main()
