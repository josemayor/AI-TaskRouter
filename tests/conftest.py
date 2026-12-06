from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client() -> Iterator[TestClient]:
    with TestClient(app) as test_client:
        yield test_client


# ¿Y qué es una fixture?
# Una fixture es un componente reutilizable que prepara los recursos necesarios para
# ejecutar una prueba. En nuestro caso, proporciona una instancia de TestClient a
# cada test que la solicite.

# Pytest detecta automáticamente el fichero conftest.py, por lo que no necesitaremos
# importar la fixture desde los demás ficheros.
