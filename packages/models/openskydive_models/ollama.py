import json
from urllib.request import Request, urlopen

from .base import ModelRequest, ModelResponse


class OllamaProvider:
    def __init__(
        self,
        model: str,
        base_url: str = "http://127.0.0.1:11434",
        timeout: int = 120,
    ):
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def generate(self, request: ModelRequest) -> ModelResponse:
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": request.system},
                {"role": "user", "content": request.prompt},
            ],
            "stream": False,
            "options": {
                "temperature": request.temperature,
            },
        }

        http_request = Request(
            f"{self.base_url}/api/chat",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        with urlopen(http_request, timeout=self.timeout) as response:
            data = json.loads(response.read().decode("utf-8"))

        return ModelResponse(
            text=data["message"]["content"],
            provider="ollama",
            model=self.model,
        )
