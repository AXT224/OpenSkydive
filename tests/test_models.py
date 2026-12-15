import unittest

from openskydive_models import ModelRouter, ModelResponse


class FakeProvider:
    def generate(self, request):
        return ModelResponse(
            text=f"Received: {request.prompt}",
            provider="fake",
            model="test-model",
        )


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

        self.assertEqual(
            result.text,
            "Received: Hello OpenSkydive",
        )

    def test_unknown_provider(self):
        with self.assertRaises(ValueError):
            self.router.generate(
                provider_name="missing",
                prompt="Hello",
            )


if __name__ == "__main__":
    unittest.main()
