from uuid import UUID

import pytest
from fastapi.testclient import TestClient

VALID_PAYLOAD = {
    "instruction": "Summarize this text",
    "content": "Artificial intelligence is transforming software engineering.",
}


# Este endpoint es el más importante del proyecto y, por tanto,
# el que necesita mayor número de pruebas.


def test_create_task(client: TestClient) -> None:
    response = client.post("/tasks", json=VALID_PAYLOAD)

    assert response.status_code == 200

    data = response.json()

    assert data["task_type"] == "unknown"
    assert data["status"] == "pending"
    assert data["handler"] is None
    assert data["result"] is None
    assert data["execution_time_ms"] is None


def test_task_id_is_valid_uuid(client: TestClient) -> None:
    response = client.post("/tasks", json=VALID_PAYLOAD)

    assert response.status_code == 200

    task_id = response.json()["task_id"]

    assert UUID(task_id).version == 4


def test_tasks_have_unique_ids(client: TestClient) -> None:
    response1 = client.post("/tasks", json=VALID_PAYLOAD)
    response2 = client.post("/tasks", json=VALID_PAYLOAD)

    assert response1.status_code == 200
    assert response2.status_code == 200

    assert response1.json()["task_id"] != response2.json()["task_id"]


# Pytest ejecutará la misma función de testing una vez por cada conjunto de parámetros.
# En nuestro caso, una única función genera nueve pruebas independientes.
# Esto evita duplicar código y facilita añadir nuevos casos de prueba.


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
    payload: dict[str, object],
) -> None:
    response = client.post("/tasks", json=payload)

    assert response.status_code == 422
