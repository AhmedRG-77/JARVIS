import unittest

from core.model_router import ModelRouter
from core.tests.fakes import FakeProvider
from core.tests.router_case import RouterTestCase


TABLE_COLUMNS = [
    "provider_name",
    "average_response_time",
    "success_count",
    "failure_count",
    "consecutive_failures"
]


class RestartBehaviorTests(RouterTestCase):
    """Recent state is memory-only. A restart resets it.

    Persisted: success_count, failure_count, average_response_time.
    Memory-only: failure_score, active consecutive_failures, cooldown.
    The consecutive_failures column stays in the table for compatibility
    but the router only ever writes 0 there.
    """

    def new_router(self):

        return ModelRouter(
            performance_store=self.store,
            allow_test_providers=True,
            clock=self.clock
        )

    def test_restart_resets_recent_state_but_keeps_lifetime_counts(self):

        a = self.add("A", priority=10)
        a.fail = True

        self.router.ask("hi")
        self.clock.advance(16)
        self.router.ask("hi")

        # Before the restart the live counter is 2, and it is NOT in the
        # database. Only the lifetime counts are.
        self.assertEqual(
            self.router.performance["A"]["consecutive_failures"], 2
        )
        saved = self.store.load_stats("A")
        self.assertEqual(saved["failure_count"], 2)
        self.assertEqual(saved["consecutive_failures"], 0)
        self.assertGreater(self.router.get_failure_score("A"), 0.4)

        # "Restart": a brand-new router on the same database.
        restarted = self.new_router()

        new_a = FakeProvider("A")
        restarted.register_provider("A", new_a, priority=10)

        stats = restarted.performance["A"]

        # Lifetime counters survive the restart.
        self.assertEqual(stats["failure_count"], 2)
        self.assertEqual(stats["success_count"], 0)

        # Recent state does not.
        self.assertEqual(stats["consecutive_failures"], 0)
        self.assertEqual(stats["next_retry_time"], 0)
        self.assertEqual(restarted.get_failure_score("A"), 0.0)
        self.assertEqual(restarted.get_provider_state("A"), "Healthy")

        # The first failure after a restart starts from the base cooldown.
        new_a.fail = True
        restarted.ask("hi")

        self.assertEqual(restarted.get_cooldown_remaining("A"), 15)

    def test_active_consecutive_failures_is_never_persisted(self):

        a = self.add("A", priority=10)
        a.fail = True

        for expected_live_count in (1, 2, 3):

            self.router.ask("hi")

            self.assertEqual(
                self.router.performance["A"]["consecutive_failures"],
                expected_live_count
            )
            self.assertEqual(
                self.store.load_stats("A")["consecutive_failures"], 0
            )

            self.clock.advance(200)

        # A success leaves the live counter and the database at 0.
        a.fail = False
        self.router.ask("hi")

        self.assertEqual(
            self.router.performance["A"]["consecutive_failures"], 0
        )
        self.assertEqual(
            self.store.load_stats("A")["consecutive_failures"], 0
        )

    def test_lifetime_values_are_persisted_after_every_outcome(self):

        a = self.add("A", priority=10)

        self.router.ask("hi")

        saved = self.store.load_stats("A")
        self.assertEqual(saved["success_count"], 1)
        self.assertEqual(saved["failure_count"], 0)
        self.assertGreaterEqual(saved["average_response_time"], 0)
        self.assertEqual(
            saved["average_response_time"],
            self.router.performance["A"]["average_response_time"]
        )

        a.fail = True
        self.router.ask("hi")

        saved = self.store.load_stats("A")
        self.assertEqual(saved["success_count"], 1)
        self.assertEqual(saved["failure_count"], 1)
        self.assertEqual(
            saved["average_response_time"],
            self.router.performance["A"]["average_response_time"]
        )

    def test_average_response_time_survives_restart(self):

        self.add("A", priority=10)
        self.router.ask("hi")

        self.store.save_stats("A", {
            "average_response_time": 0.75,
            "success_count": 4,
            "failure_count": 1,
            "consecutive_failures": 0
        })

        restarted = self.new_router()
        restarted.register_provider("A", FakeProvider("A"), priority=10)

        stats = restarted.performance["A"]

        self.assertEqual(stats["average_response_time"], 0.75)
        self.assertEqual(stats["success_count"], 4)
        self.assertEqual(stats["failure_count"], 1)

    def test_legacy_consecutive_failures_value_is_ignored_and_cleared(self):

        # A database written by an older version of J.A.R.V.I.S
        # may hold a non-zero consecutive_failures value.
        self.store.save_stats("A", {
            "average_response_time": 0.5,
            "success_count": 3,
            "failure_count": 5,
            "consecutive_failures": 7
        })

        a = self.add("A", priority=10)

        # Ignored in memory ...
        self.assertEqual(
            self.router.performance["A"]["consecutive_failures"], 0
        )

        # ... and replaced with 0 the next time the router saves.
        self.router.ask("hi")
        self.assertEqual(
            self.store.load_stats("A")["consecutive_failures"], 0
        )

        a.fail = True
        self.clock.advance(1)
        self.router.ask("hi")
        self.assertEqual(self.router.get_cooldown_remaining("A"), 15)

    def test_recent_failure_score_is_never_written_to_the_database(self):

        a = self.add("A", priority=10)
        a.fail = True
        self.router.ask("hi")

        # The score cannot be stored: the table has no column for it.
        columns = [
            row[1]
            for row in self.store.connection.execute(
                "PRAGMA table_info(provider_performance)"
            )
        ]

        self.assertEqual(columns, TABLE_COLUMNS)

        # And a restart starts from a clean score.
        restarted = self.new_router()
        restarted.register_provider("A", FakeProvider("A"), priority=10)

        self.assertGreater(self.router.get_failure_score("A"), 0)
        self.assertEqual(restarted.get_failure_score("A"), 0.0)


if __name__ == "__main__":
    unittest.main()
