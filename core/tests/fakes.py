from core.providers import BaseProvider


class FakeClock:
    """A clock the test controls. Pass it as ModelRouter(clock=...).

    It starts well above zero because the router uses 0 to mean
    "no cooldown".
    """

    def __init__(self, start=1000.0):

        self.now = start

    def __call__(self):

        return self.now

    def advance(self, seconds):

        self.now += seconds


class FakeProvider(BaseProvider):
    """A scripted provider for tests. Never use it in production code.

    Set `fail = True` to make ask() raise, and read `calls` to see how
    many times the router actually used this provider.
    """

    is_test_only = True

    def __init__(self, name="Fake AI", response=None):

        self.name = name
        self.response = response or f"[{name}] fake reply"
        self.fail = False
        self.calls = 0

    def ask(self, message, history=None):

        self.calls += 1

        if self.fail:
            raise ConnectionError("Simulated provider failure.")

        return self.response
