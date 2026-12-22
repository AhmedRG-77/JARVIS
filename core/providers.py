
class BaseProvider:

    # Providers that exist only for automated tests set this to True.
    # ModelRouter refuses them unless allow_test_providers=True.
    is_test_only = False

    def ask(self, message, history=None):
        raise NotImplementedError(
            "Provider must implement the ask method."
        )


class GeminiProvider(BaseProvider):

    def __init__(self, brain, model=None):
        self.brain = brain

        # None means the brain's main model.
        self.model = model

    def ask(self, message, history=None):
        return self.brain.ask(message, history, model=self.model)
