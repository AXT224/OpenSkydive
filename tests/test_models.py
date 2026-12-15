import unittest

from openskydive_models import (
    ModelRouter,
    ModelResponse,
    AllProvidersFailed,
)


class FakeProvider:
    def generate(self, request):
        return ModelResponse(
            text=f"Received: {request.prompt}",
            provider="fake",
            model="test-model",
        )


class FailingProvider:
    def generate(self, request):
        raise ConnectionError("Provider unavailable")


class InvalidKeyProvider:
    def generate(self, request):
        raise ValueError("Invalid API key")


class ModelRouterTests(unittest.TestCase):

    def setUp(self):
        self.router = ModelRouter()
        self.router.register("test", FakeProvider())

    def test_provider_registration(self):
        self.assertIn("test", self.router.providers)

    def test_model_generation(self):
        result = self.router.generate(
            provider_name="test",
            prompt="Hello OpenSkydive",
        )
        self.assertEqual(result.text, "Received: Hello OpenSkydive")

    def test_unknown_provider(self):
        with self.assertRaises(ValueError):
            self.router.generate("missing", "Hello")

    def test_fallback_after_connection_failure(self):
        self.router.register("offline", FailingProvider())

        result = self.router.generate_with_fallback(
            ["offline", "test"],
            "Hello",
        )

        self.assertEqual(result.text, "Received: Hello")
        self.assertEqual(self.router.stats["offline"].failures, 1)
        self.assertEqual(self.router.stats["test"].successes, 1)

    def test_authentication_error_does_not_fallback(self):
        self.router.register("invalid", InvalidKeyProvider())

        with self.assertRaises(ValueError):
            self.router.generate_with_fallback(
                ["invalid", "test"],
                "Hello",
            )

        self.assertEqual(self.router.stats["test"].successes, 0)

    def test_all_providers_failed(self):
        self.router.register("offline", FailingProvider())

        with self.assertRaises(AllProvidersFailed):
            self.router.generate_with_fallback(
                ["offline"],
                "Hello",
            )

    def test_usage_statistics(self):
        self.router.generate("test", "Hello")
        stats = self.router.get_stats()

        self.assertEqual(stats["test"]["successes"], 1)
        self.assertEqual(stats["test"]["failures"], 0)


if __name__ == "__main__":
    unittest.main()
