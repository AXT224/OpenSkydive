import json
from urllib.request import Request, urlopen

from .base import ModelRequest, ModelResponse


class OpenAICompatibleProvider:
    def __init__(
        self,
        model: str,
        api_key: str,
        base_url: str = "https://api.openai.com/v1",
        timeout: int = 120,
    ):
        if not api_key:
            raise ValueError("An API key is required.")

        self.model = model
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def generate(self, request: ModelRequest) -> ModelResponse:
        messages = []

        if request.system:
            messages.append({
                "role": "system",
                "content": request.system,
            })

        messages.append({
            "role": "user",
            "content": request.prompt,
        })

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": request.temperature,
        }

        http_request = Request(
            f"{self.base_url}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            },
            method="POST",
        )

        with urlopen(http_request, timeout=self.timeout) as response:
            data = json.loads(response.read().decode("utf-8"))

        return ModelResponse(
            text=data["choices"][0]["message"]["content"],
            provider="openai_compatible",
            model=self.model,
        )
