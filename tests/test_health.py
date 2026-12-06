from fastapi.testclient import TestClient


def test_health_check(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


# Fíjate en que simplemente declaramos client como parámetro de la función.
# Pytest se encarga de inyectar la fixture que hemos definido en conftest.py,
# y que nos proporciona un TestClient listo para usar.
