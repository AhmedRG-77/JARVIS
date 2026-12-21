
class BaseProvider:

    def ask(self, message, history=None):
        raise NotImplementedError(
            "Provider must implement the ask method."
        )


class GeminiProvider(BaseProvider):

    def __init__(self, brain):
        self.brain = brain

    def ask(self, message, history=None):
        return self.brain.ask(message, history)


class TestProvider(BaseProvider):

    def __init__(self, name="Test AI"):
        self.name = name

    def ask(self, message, history=None):
        return (
            f"[{self.name}] "
            f"تم استلام رسالتك بنجاح. "
            f"هذا رد تجريبي لاختبار نظام تعدد النماذج."
        )
