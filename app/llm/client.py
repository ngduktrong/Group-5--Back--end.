from typing import Any

import httpx

from app.core.config import get_settings


class LLMError(Exception):
    pass


class LLMClient:
    def __init__(
        self,
        *,
        timeout: float = 30.0,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        settings = get_settings()
        self.api_key = settings.llm_api_key
        self.model = settings.llm_model
        self.base_url = settings.llm_base_url.rstrip("/")
        self.timeout = timeout
        self.transport = transport

    def is_configured(self) -> bool:
        return bool(self.api_key and self.model and self.base_url)

    def chat_completion(self, messages: list[dict[str, str]]) -> str:
        if not self.is_configured():
            raise LLMError("LLM configuration is incomplete")

        url = f"{self.base_url}/chat/completions"
        try:
            with httpx.Client(timeout=self.timeout, transport=self.transport) as client:
                response = client.post(
                    url,
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                    },
                    json={"model": self.model, "messages": messages},
                )
        except (httpx.TimeoutException, httpx.RequestError) as exc:
            raise LLMError("LLM request failed") from exc

        if response.status_code != 200:
            raise LLMError(f"LLM request failed with status {response.status_code}")

        try:
            payload: dict[str, Any] = response.json()
            content = payload["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError, ValueError) as exc:
            raise LLMError("LLM response was malformed") from exc

        if not isinstance(content, str) or not content.strip():
            raise LLMError("LLM response was malformed")
        return content

