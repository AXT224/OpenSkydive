import socket
import time
from dataclasses import dataclass, field
from urllib.error import HTTPError, URLError

from .base import ModelProvider, ModelRequest, ModelResponse


@dataclass
class ProviderStats:
    successes: int = 0
    failures: int = 0
    total_latency_ms: float = 0.0

    @property
    def average_latency_ms(self):
        if self.successes == 0:
            return 0.0
        return self.total_latency_ms / self.successes


@dataclass
class AllProvidersFailed(Exception):
    errors: dict[str, str] = field(default_factory=dict)

    def __str__(self):
        details = "; ".join(
            f"{name}: {error}" for name, error in self.errors.items()
        )
        return f"All providers failed. {details}"


class ModelRouter:
    def __init__(self):
        self.providers: dict[str, ModelProvider] = {}
        self.stats: dict[str, ProviderStats] = {}

    def register(self, name: str, provider: ModelProvider):
        if not name:
            raise ValueError("Provider name cannot be empty.")

        self.providers[name] = provider
        self.stats[name] = ProviderStats()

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

        started = time.perf_counter()

        try:
            result = self.providers[provider_name].generate(request)
        except Exception:
            self.stats[provider_name].failures += 1
            raise

        elapsed = (time.perf_counter() - started) * 1000
        stats = self.stats[provider_name]
        stats.successes += 1
        stats.total_latency_ms += elapsed

        return result

    @staticmethod
    def is_retryable(error: Exception) -> bool:
        if isinstance(error, HTTPError):
            return error.code in {408, 425, 429} or error.code >= 500

        if isinstance(error, (TimeoutError, ConnectionError, socket.timeout)):
            return True

        if isinstance(error, URLError):
            return True

        return False

    def generate_with_fallback(
        self,
        provider_names: list[str],
        prompt: str,
        system: str = "",
        temperature: float = 0.2,
    ) -> ModelResponse:

        if not provider_names:
            raise ValueError("At least one provider is required.")

        errors = {}

        for name in provider_names:
            if name not in self.providers:
                errors[name] = "Provider is not registered."
                continue

            try:
                return self.generate(
                    provider_name=name,
                    prompt=prompt,
                    system=system,
                    temperature=temperature,
                )

            except Exception as error:
                errors[name] = str(error)

                if not self.is_retryable(error):
                    raise

        raise AllProvidersFailed(errors)

    def get_stats(self):
        return {
            name: {
                "successes": stats.successes,
                "failures": stats.failures,
                "average_latency_ms": round(
                    stats.average_latency_ms, 2
                ),
            }
            for name, stats in self.stats.items()
        }
