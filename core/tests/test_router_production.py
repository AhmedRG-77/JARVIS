import unittest
from unittest import mock

import core.providers as providers
import core.router as router_module
from core.model_router import ModelRouter
from core.providers import BaseProvider, GeminiProvider
from core.router import JarvisRouter
from core.tests.fakes import FakeClock, FakeProvider
from database.performance import PerformanceStore


class ProductionRouterTests(unittest.TestCase):
    """Verify production wiring never includes test providers or touches disk.

    JarvisBrain and MemoryManager are mocked, and ModelRouter uses an
    in-memory PerformanceStore with allow_test_providers=False (the
    production default).
    """

    def make_router(self):

        clock = FakeClock()
        store = PerformanceStore(":memory:")

        def build_model_router():
            return ModelRouter(
                performance_store=store,
                allow_test_providers=False,
                clock=clock
            )

        with (
            mock.patch("core.router.JarvisBrain") as brain_class,
            mock.patch("core.router.MemoryManager") as memory_class,
            mock.patch(
                "core.router.ModelRouter",
                side_effect=build_model_router
            )
        ):
            router = JarvisRouter()

        self.addCleanup(router.close)

        return router, brain_class.return_value, memory_class.return_value, clock

    def test_providers_module_does_not_define_test_provider(self):

        self.assertFalse(hasattr(providers, "TestProvider"))
        self.assertFalse(BaseProvider.is_test_only)
        self.assertFalse(GeminiProvider(brain=None).is_test_only)

    def test_router_module_does_not_expose_test_or_fake_provider(self):

        self.assertFalse(hasattr(router_module, "TestProvider"))
        self.assertFalse(hasattr(router_module, "FakeProvider"))

    def test_jarvis_router_registers_only_production_providers(self):

        router, _, _, _ = self.make_router()

        self.assertFalse(router.model_router.allow_test_providers)
        self.assertEqual(
            list(router.model_router.providers),
            ["Gemini AI", "Gemini Fallback"]
        )
        self.assertNotIn("Backup AI", router.model_router.providers)

        for name, entry in router.model_router.providers.items():

            provider = entry["provider"]

            self.assertFalse(
                getattr(provider, "is_test_only", False),
                f"Provider '{name}' must not be marked test-only."
            )
            self.assertNotIsInstance(provider, FakeProvider)
            self.assertNotIn(
                type(provider).__name__,
                {"TestProvider", "FakeProvider"}
            )

        self.assertIsInstance(
            router.model_router.providers["Gemini AI"]["provider"],
            GeminiProvider
        )

    def test_jarvis_router_refuses_fake_provider_registration(self):

        router, _, _, _ = self.make_router()

        with self.assertRaises(ValueError):
            router.model_router.register_provider(
                "Fake AI",
                FakeProvider("Fake AI")
            )

        self.assertNotIn("Fake AI", router.model_router.providers)

    def test_health_report_includes_recent_failure_score(self):

        router, brain, _, clock = self.make_router()

        # Before any requests, score starts at 0.00.
        initial_report = router.get_health_report()
        self.assertIn("Provider: Gemini AI", initial_report)
        self.assertIn("Recent failure score: 0.00", initial_report)

        # Trigger one failure and verify the updated score appears.
        brain.ask.side_effect = ConnectionError("Simulated outage.")
        router.model_router.ask("hi")
        clock.advance(16)

        expected_score = router.model_router.get_failure_score("Gemini AI")
        self.assertAlmostEqual(expected_score, 0.29, delta=0.01)

        report_text = router.get_health_report()
        self.assertIn(
            f"Recent failure score: {expected_score:.2f}",
            report_text
        )

        # Verify health_monitor dictionary agrees with the router score.
        report_data = router.health_monitor.get_provider_report()["Gemini AI"]
        self.assertEqual(report_data["recent_failure_score"], expected_score)

    def test_health_command_returns_score_without_calling_brain_or_memory(self):

        router, brain, memory, _ = self.make_router()

        response = router.process("health")

        self.assertIn("Recent failure score: 0.00", response)
        brain.ask.assert_not_called()
        memory.save_message.assert_not_called()

    def test_health_report_with_no_providers(self):

        router, _, _, _ = self.make_router()
        router.model_router.providers.clear()
        router.model_router.performance.clear()

        self.assertEqual(
            router.get_health_report(),
            "No AI providers are registered."
        )


if __name__ == "__main__":
    unittest.main()
