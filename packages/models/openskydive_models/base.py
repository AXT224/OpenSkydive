from dataclasses import dataclass
from typing import Protocol


@dataclass
class ModelRequest:
    prompt: str
    system: str = ""
    temperature: float = 0.2


@dataclass
class ModelResponse:
    text: str
    provider: str
    model: str


class ModelProvider(Protocol):
    def generate(self, request: ModelRequest) -> ModelResponse:
        ...
