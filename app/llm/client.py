import time
from collections.abc import Callable
from typing import Any

import httpx

from app.core.config import get_settings

RETRY_STATUS = {429, 500, 502, 503, 504}


class LLMError(Exception):
    """Lỗi cấu hình, gọi provider hoặc phản hồi LLM không hợp lệ."""

    pass


class LLMClient:
    """Client gọi endpoint chat completions tương thích OpenAI."""

    def __init__(
        self,
        *,
        timeout: float = 45.0,
        max_retries: int = 1,
        backoff: float = 1.0,
        transport: httpx.BaseTransport | None = None,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        """Nạp API key, model, base URL và các tham số retry từ settings."""
        settings = get_settings()
        self.api_key = settings.llm_api_key
        self.model = settings.llm_model
        self.base_url = settings.llm_base_url.rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries
        self.backoff = backoff
        self.transport = transport
        self.sleep = sleep

    def is_configured(self) -> bool:
        """Kiểm tra đủ API key, model và base URL để gọi LLM."""
        return bool(self.api_key and self.model and self.base_url)

    def _delay(self, response: httpx.Response | None, attempt: int) -> float:
        """Tính thời gian chờ retry từ Retry-After hoặc backoff tăng dần."""
        if response is not None:
            retry_after = response.headers.get("retry-after", "")
            if retry_after.isdigit():
                return min(float(retry_after), 10.0)
        return self.backoff * (2**attempt)

    def chat_completion(self, messages: list[dict[str, str]]) -> str:
        """Gửi messages tới LLM và trả nội dung assistant.

        Thử lại khi timeout/mất mạng hoặc status 429/500/502/503/504.
        Status khác hoặc phản hồi response body sai cấu trúc sẽ ném
        ``LLMError``.
        """
        if not self.is_configured():
            raise LLMError("LLM configuration is incomplete")

        url = f"{self.base_url}/chat/completions"
        body = {"model": self.model, "messages": messages, "temperature": 0}
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        failure = "LLM request failed"
        for attempt in range(self.max_retries + 1):
            response: httpx.Response | None = None
            try:
                with httpx.Client(timeout=self.timeout, transport=self.transport) as http:
                    response = http.post(url, headers=headers, json=body)
            except (httpx.TimeoutException, httpx.RequestError):
                failure = "LLM request failed"
            else:
                if response.status_code == 200:
                    return self._content(response)
                failure = f"LLM request failed with status {response.status_code}"
                if response.status_code not in RETRY_STATUS:
                    raise LLMError(failure)
            if attempt < self.max_retries:
                self.sleep(self._delay(response, attempt))
        raise LLMError(failure)

    @staticmethod
    def _content(response: httpx.Response) -> str:
        """Lấy chuỗi nội dung assistant từ response OpenAI-compatible."""
        try:
            payload: dict[str, Any] = response.json()
            content = payload["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError, ValueError) as exc:
            raise LLMError("LLM response was malformed") from exc
        if not isinstance(content, str) or not content.strip():
            raise LLMError("LLM response was malformed")
        return content
