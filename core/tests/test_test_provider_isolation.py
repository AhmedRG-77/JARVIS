import unittest
from unittest import mock

from core.model_router import ModelRouter
from core.providers import BaseProvider, GeminiProvider
from core.tests.fakes import FakeProvider
from database.performance import PerformanceStore


UNAVAILABLE = "All AI providers are currently unavailable."


class StubProductionProvider(BaseProvider):
    """Stands in for a real provider. It is not marked test-only."""

    def ask(self, message, history=None):
        return "real reply"


class TestProviderIsolationTests(unittest.TestCase):

    def make_store(self):

        store = PerformanceStore(":memory:")
        self.addCleanup(store.close)

        return store

    def test_real_providers_are_not_test_only(self):

        self.assertFalse(BaseProvider.is_test_only)
        self.assertFalse(GeminiProvider(brain=None).is_test_only)

    def test_fake_provider_is_marked_test_only(self):

        self.assertTrue(FakeProvider().is_test_only)

    def test_default_router_refuses_fake_provider(self):

        store = self.make_store()
        router = ModelRouter(performance_store=store)

        with self.assertRaises(ValueError):
            router.register_provider("Fake AI", FakeProvider("Fake AI"))

        self.assertEqual(router.providers, {})
        self.assertEqual(router.performance, {})
        self.assertIsNone(store.load_stats("Fake AI"))

    def test_refused_fake_provider_never_answers(self):

        router = ModelRouter(performance_store=self.make_store())
        fake = FakeProvider("Fake AI")

        with self.assertRaises(ValueError):
            router.register_provider("Fake AI", fake)

        self.assertEqual(router.ask("Hello"), UNAVAILABLE)
        self.assertEqual(fake.calls, 0)

    def test_router_accepts_fake_provider_only_when_allowed(self):

        router = ModelRouter(
            performance_store=self.make_store(),
            allow_test_providers=True
        )

        router.register_provider("Fake AI", FakeProvider("Fake AI"))

        self.assertIn("Fake AI", router.providers)
        self.assertEqual(router.ask("Hello"), "[Fake AI] fake reply")

    def test_router_accepts_normal_provider_by_default(self):

        router = ModelRouter(performance_store=self.make_store())

        router.register_provider("Real AI", StubProductionProvider())

        self.assertIn("Real AI", router.providers)
        self.assertEqual(router.ask("Hello"), "real reply")

    def test_injected_store_is_used_and_default_store_is_never_built(self):

        store = self.make_store()

        with mock.patch(
            "core.model_router.PerformanceStore",
            side_effect=AssertionError(
                "The default PerformanceStore must not be built."
            )
        ):
            router = ModelRouter(performance_store=store)

        router.register_provider("Real AI", StubProductionProvider())
        router.ask("Hello")

        self.assertIs(router.performance_store, store)
        self.assertEqual(store.load_stats("Real AI")["success_count"], 1)

    def test_router_without_arguments_still_builds_the_default_store(self):

        # The store class is mocked so the real database is not opened.
        with mock.patch("core.model_router.PerformanceStore") as store_class:
            router = ModelRouter()

        store_class.assert_called_once_with()
        self.assertIs(router.performance_store, store_class.return_value)
        self.assertFalse(router.allow_test_providers)


if __name__ == "__main__":
    unittest.main()
