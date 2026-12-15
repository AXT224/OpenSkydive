from .base import ModelProvider, ModelRequest, ModelResponse


class ModelRouter:
    def __init__(self):
        self.providers: dict[str, ModelProvider] = {}

    def register(self, name: str, provider: ModelProvider):
        if not name:
            raise ValueError("Provider name cannot be empty.")

        self.providers[name] = provider

    def generate(
        self,
        provider_name: str,
        prompt: str,
        system: str = "",
        temperature: float = 0.2,
    ) -> ModelResponse:

        if provider_name not in self.providers:
            raise ValueError(
                f"Provider '{provider_name}' is not registered."
            )

        request = ModelRequest(
            prompt=prompt,
            system=system,
            temperature=temperature,
        )

        return self.providers[provider_name].generate(request)
