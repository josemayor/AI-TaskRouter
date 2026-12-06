from fastapi.testclient import TestClient


def test_get_capabilities(client: TestClient) -> None:
    response = client.get("/capabilities")

    assert response.status_code == 200

    data = response.json()

    assert set(data["supported_tasks"]) == {
        "summarize",
        "extract",
        "classify",
    }
