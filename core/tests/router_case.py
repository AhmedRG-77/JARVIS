import contextlib
import io
import unittest

from core.model_router import ModelRouter
from core.tests.fakes import FakeClock, FakeProvider
from database.performance import PerformanceStore


class RouterTestCase(unittest.TestCase):
    """Base class: a router on a fake clock and an in-memory database.

    Nothing here touches the real J.A.R.V.I.S database or the real clock.
    """

    def setUp(self):

        # The router prints a line whenever a provider fails.
        # Capture it so test output stays clean.
        self.output = io.StringIO()
        self.enterContext(contextlib.redirect_stdout(self.output))

        self.clock = FakeClock()

        self.store = PerformanceStore(":memory:")
        self.addCleanup(self.store.close)

        self.router = ModelRouter(
            performance_store=self.store,
            allow_test_providers=True,
            clock=self.clock
        )

    def add(self, name, priority):

        provider = FakeProvider(name)
        self.router.register_provider(name, provider, priority=priority)

        return provider

    def make_degraded(self, name, score=0.9):

        stats = self.router.performance[name]
        stats["failure_score"] = score
        stats["score_updated_at"] = self.clock()
