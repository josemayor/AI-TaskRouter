from collections.abc import Iterator
from unittest.mock import AsyncMock, Mock
from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from app.core.classifier import IntentClassifier
from app.core.execution import TaskExecutionService
from app.core.router import TaskRouter
from app.dependencies import get_execution_service
from app.handlers.summarize import SummarizeHandler
from app.main import app
from app.models import (
    IntentClassification,
    SummaryResult,
    TaskType,
)

VALID_PAYLOAD = {
    "instruction": "Summarize this text",
    "content": "Artificial intelligence is transforming software engineering.",
}


@pytest.fixture
def execution_service() -> Iterator[TaskExecutionService]:
    classifier = Mock(spec=IntentClassifier)

    classifier.classify = AsyncMock(
        return_value=IntentClassification(
            task_type=TaskType.SUMMARIZE,
            reasoning="Test classification",
        )
    )

    handler = Mock(spec=SummarizeHandler)

    handler.execute = AsyncMock(
        return_value=SummaryResult(
            summary="Test summary",
        )
    )

    task_router = TaskRouter(
        handlers={
            TaskType.SUMMARIZE: handler,
        }
    )

    service = TaskExecutionService(
        classifier=classifier,
        router=task_router,
    )

    app.dependency_overrides[get_execution_service] = lambda: service

    try:
        yield service
    finally:
        app.dependency_overrides.pop(
            get_execution_service,
            None,
        )


def test_create_task(
    client: TestClient,
    execution_service: TaskExecutionService,
) -> None:
    response = client.post(
        "/tasks",
        json=VALID_PAYLOAD,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["task_type"] == "summarize"
    assert data["status"] == "completed"
    assert data["handler"] is not None
    assert data["result"] == {
        "summary": "Test summary",
    }
    assert data["execution_time_ms"] >= 0


def test_task_id_is_valid_uuid(
    client: TestClient,
    execution_service: TaskExecutionService,
) -> None:
    response = client.post(
        "/tasks",
        json=VALID_PAYLOAD,
    )

    assert response.status_code == 200
    assert UUID(response.json()["task_id"]).version == 4


def test_tasks_have_unique_ids(
    client: TestClient,
    execution_service: TaskExecutionService,
) -> None:
    response1 = client.post(
        "/tasks",
        json=VALID_PAYLOAD,
    )

    response2 = client.post(
        "/tasks",
        json=VALID_PAYLOAD,
    )

    assert response1.status_code == 200
    assert response2.status_code == 200

    assert response1.json()["task_id"] != response2.json()["task_id"]


@pytest.mark.parametrize(
    "payload",
    [
        {"instruction": "", "content": "Example text"},
        {"instruction": "Summarize", "content": ""},
        {"instruction": "Summarize"},
        {"content": "Example text"},
        {"instruction": "a" * 2001, "content": "Example"},
        {"instruction": "Summarize", "content": "a" * 50001},
        {"instruction": 123, "content": "Example text"},
        {"instruction": "Summarize", "content": None},
        {},
    ],
)
def test_create_task_invalid_payload(
    client: TestClient,
    execution_service: TaskExecutionService,
    payload: dict[str, object],
) -> None:
    response = client.post(
        "/tasks",
        json=payload,
    )

    assert response.status_code == 422
