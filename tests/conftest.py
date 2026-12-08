from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.config import get_settings
from app.main import app


@pytest.fixture
def client(
    monkeypatch: pytest.MonkeyPatch,
) -> Iterator[TestClient]:
    monkeypatch.setenv(
        "LLM_BASE_URL",
        "http://localhost:1234/v1",
    )
    monkeypatch.setenv("LLM_API_KEY", "test-key")
    monkeypatch.setenv("LLM_MODEL", "test-model")

    get_settings.cache_clear()

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        get_settings.cache_clear()


# ¿Y qué es una fixture?
# Una fixture es un componente reutilizable que prepara los recursos necesarios para
# ejecutar una prueba. En nuestro caso, proporciona una instancia de TestClient a
# cada test que la solicite.

# Pytest detecta automáticamente el fichero conftest.py, por lo que no necesitaremos
# importar la fixture desde los demás ficheros.
