import httpx
import pytest

import app.llm.classification as classification
from app.core.config import settings
from app.llm.client import LLMClient, LLMError


class FakeLLMClient:
    def __init__(self, response: str | Exception) -> None:
        self.response = response

    def chat_completion(self, messages: list[dict[str, str]]) -> str:
        if isinstance(self.response, Exception):
            raise self.response
        return self.response


def test_classify_with_llm_returns_valid_topic(monkeypatch) -> None:
    monkeypatch.setattr(
        classification,
        "LLMClient",
        lambda: FakeLLMClient('{"topic":"Dự án","confidence":0.9}'),
    )

    result = classification.classify_with_llm(
        "Khối lượng sprint nhiều",
        ["Dự án", "Mentor", "Khác"],
    )

    assert result.topic == "Dự án"
    assert result.source == "llm"
    assert result.confidence == 0.9


def test_classify_with_llm_returns_fallback_for_unknown_topic(monkeypatch) -> None:
    monkeypatch.setattr(
        classification,
        "LLMClient",
        lambda: FakeLLMClient('{"topic":"Chủ đề ngoài","confidence":0.8}'),
    )

    result = classification.classify_with_llm(
        "Góp ý chung",
        ["Dự án", "Mentor", "Khác"],
    )

    assert result.topic == "Khác"


@pytest.mark.parametrize(
    "response",
    [
        "not json",
        "[]",
        "{}",
    ],
)
def test_classify_with_llm_rejects_malformed_response(monkeypatch, response: str) -> None:
    monkeypatch.setattr(
        classification,
        "LLMClient",
        lambda: FakeLLMClient(response),
    )

    with pytest.raises(LLMError):
        classification.classify_with_llm("Nội dung", ["Dự án", "Khác"])


@pytest.mark.parametrize(
    ("confidence", "expected"),
    [
        ('"high"', None),
        ("true", None),
        ("2", 1.0),
        ("-0.5", 0.0),
    ],
)
def test_confidence_is_normalized(monkeypatch, confidence: str, expected: float | None) -> None:
    monkeypatch.setattr(
        classification,
        "LLMClient",
        lambda: FakeLLMClient(
            f'{{"topic":"Dự án","confidence":{confidence}}}'
        ),
    )

    result = classification.classify_with_llm(
        "Nội dung dự án",
        ["Dự án", "Khác"],
    )

    assert result.confidence == expected


def test_llm_client_maps_timeout_to_llm_error(monkeypatch) -> None:
    monkeypatch.setattr(settings, "llm_api_key", "test-key")
    monkeypatch.setattr(settings, "llm_model", "test-model")
    monkeypatch.setattr(settings, "llm_base_url", "https://example.com")

    def timeout(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("timeout", request=request)

    client = LLMClient(transport=httpx.MockTransport(timeout))
    with pytest.raises(LLMError):
        client.chat_completion([{"role": "user", "content": "Ping"}])


@pytest.mark.parametrize("status", [429, 500])
def test_llm_client_maps_http_errors_to_llm_error(monkeypatch, status: int) -> None:
    monkeypatch.setattr(settings, "llm_api_key", "test-key")
    monkeypatch.setattr(settings, "llm_model", "test-model")
    monkeypatch.setattr(settings, "llm_base_url", "https://example.com")

    transport = httpx.MockTransport(
        lambda request: httpx.Response(status, json={"error": "failed"})
    )
    client = LLMClient(transport=transport)
    with pytest.raises(LLMError):
        client.chat_completion([{"role": "user", "content": "Ping"}])


def test_llm_client_maps_malformed_json_response_to_llm_error(monkeypatch) -> None:
    monkeypatch.setattr(settings, "llm_api_key", "test-key")
    monkeypatch.setattr(settings, "llm_model", "test-model")
    monkeypatch.setattr(settings, "llm_base_url", "https://example.com")

    transport = httpx.MockTransport(
        lambda request: httpx.Response(200, text="not json")
    )
    client = LLMClient(transport=transport)
    with pytest.raises(LLMError):
        client.chat_completion([{"role": "user", "content": "Ping"}])
