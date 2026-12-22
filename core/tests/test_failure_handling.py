
import sqlite3
import unittest
from types import SimpleNamespace
from unittest import mock

from google.genai import errors, types

import core.brain as brain_module
from core.brain import JarvisBrain
from core.errors import (
    NoReplyError,
    ProvidersUnavailableError,
    classify_error,
    describe_failure
)
from core.model_router import ModelRouter
from core.router import LEGACY_ERROR_REPLY, JarvisRouter, completed_turns
from core.tests.fakes import FakeClock
from core.tests.router_case import RouterTestCase
from database.memory import MemoryManager
from database.performance import PerformanceStore


def api_error(code, message="simulated"):

    return errors.APIError(
        code, {"error": {"code": code, "message": message}}
    )


def reply(text):

    parts = [types.Part(text=text)] if text else []

    return types.GenerateContentResponse(candidates=[
        types.Candidate(content=types.Content(role="model", parts=parts))
    ])


class BrainTests(unittest.TestCase):

    def setUp(self):

        self.enterContext(
            mock.patch.object(brain_module, "GEMINI_API_KEY", "dummy")
        )
        client_class = self.enterContext(
            mock.patch.object(brain_module.genai, "Client")
        )
        self.sleep = self.enterContext(
            mock.patch.object(brain_module.time, "sleep")
        )
        self.brain = JarvisBrain()
        self.client_class = client_class
        self.generate = client_class.return_value.models.generate_content

    def test_client_has_a_timeout(self):

        options = self.client_class.call_args.kwargs["http_options"]
        self.assertGreater(options.timeout, 0)

    def test_temporary_error_is_retried(self):

        self.generate.side_effect = [api_error(503), reply("hi")]
        self.assertEqual(self.brain.ask("hello"), "hi")

    def test_retries_are_limited(self):

        self.generate.side_effect = api_error(429)
        with self.assertRaises(errors.APIError):
            self.brain.ask("hello")
        self.assertEqual(self.generate.call_count, 3)

    def test_permanent_error_is_not_retried(self):

        self.generate.side_effect = api_error(403)
        with self.assertRaises(errors.APIError):
            self.brain.ask("hello")
        self.assertEqual(self.generate.call_count, 1)

    def test_reply_without_text_raises(self):

        self.generate.return_value = reply(None)
        with self.assertRaises(NoReplyError):
            self.brain.ask("hello")

    def test_history_is_sent_as_roles(self):

        self.generate.return_value = reply("ok")
        self.brain.ask("now", [("user", "a"), ("assistant", "b")], model="m")
        sent = self.generate.call_args.kwargs
        self.assertEqual(sent["model"], "m")
        self.assertEqual(
            [(c.role, c.parts[0].text) for c in sent["contents"]],
            [("user", "a"), ("model", "b"), ("user", "now")]
        )


class RouterFailureTests(RouterTestCase):

    def test_no_reply_uses_next_provider_without_cooldown(self):

        a = self.add("A", priority=10)
        self.add("B", priority=5)
        a.ask = mock.Mock(side_effect=NoReplyError("blocked"))
        self.assertEqual(self.router.request("hi"), "[B] fake reply")
        self.assertEqual(self.router.get_cooldown_remaining("A"), 0)

    def test_failure_keeps_its_cause_during_cooldown(self):

        self.add("A", priority=10).fail = True
        for _ in range(2):
            with self.assertRaises(ProvidersUnavailableError) as caught:
                self.router.request("hi")
            self.assertIsInstance(caught.exception.cause, ConnectionError)
            self.assertEqual(caught.exception.retry_after, 15)


class ErrorMessageTests(unittest.TestCase):

    def test_classification(self):

        for error, expected in [
            (api_error(400, "API key not valid."), "key"),
            (api_error(400), "unknown"),
            (api_error(403), "key"),
            (api_error(404), "model"),
            (api_error(429), "quota"),
            (api_error(503), "server"),
            (TimeoutError(), "timeout"),
            (ConnectionError(), "network"),
            (NoReplyError(), "no_reply"),
            (None, "unknown")
        ]:
            with self.subTest(error=error):
                self.assertEqual(classify_error(error), expected)

    def test_wait_time_is_shown_only_when_there_is_one(self):

        waiting = ProvidersUnavailableError(api_error(503), 14.2)
        self.assertIn("15 seconds", describe_failure(waiting))
        self.assertIn("15 ثانية", describe_failure(waiting, arabic=True))
        self.assertNotIn(
            "Try again in",
            describe_failure(ProvidersUnavailableError(NoReplyError()))
        )


class ConversationMemoryTests(unittest.TestCase):

    def setUp(self):

        # The router prints provider failures.
        self.enterContext(mock.patch("builtins.print"))

        connect = sqlite3.connect
        with mock.patch(
            "database.memory.sqlite3",
            SimpleNamespace(connect=lambda path: connect(":memory:"))
        ):
            self.memory = MemoryManager()

        models = ModelRouter(
            performance_store=PerformanceStore(":memory:"),
            clock=FakeClock()
        )
        with (
            mock.patch("core.router.JarvisBrain") as brain_class,
            mock.patch("core.router.MemoryManager", return_value=self.memory),
            mock.patch("core.router.ModelRouter", return_value=models)
        ):
            self.router = JarvisRouter()
        self.addCleanup(self.router.close)
        self.brain = brain_class.return_value

    def test_failed_message_is_explained_and_not_saved(self):

        self.brain.ask.side_effect = api_error(403)
        self.assertIn("API key", self.router.process("hello"))
        self.assertIn("مفتاح", self.router.process("أهلا"))
        self.assertEqual(self.memory.get_recent_messages(), [])

    def test_fallback_model_answers_and_turn_is_saved(self):

        self.brain.ask.side_effect = [api_error(503), "hi"]
        self.assertEqual(self.router.process("hello"), "hi")
        self.assertEqual(
            self.memory.get_recent_messages(),
            [("user", "hello"), ("assistant", "hi")]
        )

    def test_old_error_replies_are_left_out_of_history(self):

        self.assertEqual(
            completed_turns([
                ("assistant", "cut off"),
                ("user", "a"), ("assistant", LEGACY_ERROR_REPLY),
                ("user", "unanswered"),
                ("user", "b"), ("assistant", "c")
            ]),
            [("user", "b"), ("assistant", "c")]
        )


if __name__ == "__main__":
    unittest.main()
