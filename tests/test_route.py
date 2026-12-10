from collections.abc import Iterator
from unittest.mock import AsyncMock, Mock

import pytest
from fastapi.testclient import TestClient

from app.core.classifier import IntentClassifier
from app.dependencies import get_classifier
from app.exceptions import (
    LLMConnectionError,
    LLMError,
    LLMProviderError,
    LLMResponseError,
    LLMTimeoutError,
)
from app.main import app
from app.models import IntentClassification, TaskType


# ¿Por qué estos tests no son asincronos?
# Es porque TestClient proporciona una interfaz síncrona para probar
# aplicaciones ASGI, aunque nuestros endpoints sean asíncronos.

# TestClient se encarga internamente de ejecutar nuestra aplicación asíncrona.
# No necesitamos utilizar await ni pytest.mark.asyncio en estos tests.


@pytest.fixture
def mock_classifier() -> Iterator[Mock]:
    classifier = Mock(spec=IntentClassifier)
    classifier.classify = AsyncMock()

    app.dependency_overrides[get_classifier] = (
        lambda: classifier
    )

    try:
        yield classifier
    finally:
        app.dependency_overrides.pop(get_classifier, None)


@pytest.mark.parametrize(
    ("instruction", "expected_type"),
    [
        ("Summarize this document", TaskType.SUMMARIZE),
        ("Extract customer names", TaskType.EXTRACT),
        ("Classify this ticket", TaskType.CLASSIFY),
        ("Book a flight", TaskType.UNKNOWN),
    ],
)
def test_route_task(
    client: TestClient,
    mock_classifier: Mock,
    instruction: str,
    expected_type: TaskType,
) -> None:
    mock_classifier.classify.return_value = (
        IntentClassification(
            task_type=expected_type,
            reasoning="Test classification",
        )
    )

    response = client.post(
        "/route",
        json={"instruction": instruction},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["task_type"] == expected_type.value
    assert data["reasoning"] == "Test classification"
    assert data["execution_time_ms"] >= 0

    mock_classifier.classify.assert_awaited_once_with(
        instruction
    )


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"instruction": ""},
        {"instruction": "a" * 2001},
    ],
)
def test_route_invalid_payload(
    client: TestClient,
    mock_classifier: Mock,
    payload: dict[str, object],
) -> None:
    response = client.post("/route", json=payload)

    assert response.status_code == 422

    mock_classifier.classify.assert_not_awaited()


@pytest.mark.parametrize(
    ("error", "expected_status", "expected_detail"),
    [
        (
            LLMTimeoutError("Timeout"),
            504,
            "The LLM provider timed out.",
        ),
        (
            LLMConnectionError("Connection failed"),
            503,
            "The LLM provider is unavailable.",
        ),
        (
            LLMResponseError("Invalid response"),
            502,
            "The LLM provider returned an error.",
        ),
        (
            LLMProviderError("Provider error"),
            502,
            "The LLM provider returned an error.",
        ),
    ],
)
def test_route_llm_error(
    client: TestClient,
    mock_classifier: Mock,
    error: LLMError,
    expected_status: int,
    expected_detail: str,
) -> None:
    mock_classifier.classify.side_effect = error

    response = client.post(
        "/route",
        json={"instruction": "Summarize this document"},
    )

    assert response.status_code == expected_status
    assert response.json() == {"detail": expected_detail}

    mock_classifier.classify.assert_awaited_once()