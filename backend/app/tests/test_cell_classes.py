"""
test_cell_classes.py
--------------------
Tests del catálogo de clases celulares disponibles para las correcciones:
`GET /cell-classes`.
"""

from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.clases_celulas import ClaseCelula

CELL_CLASSES_URL = "/cell-classes"

MODEL_CLASSES = {
    "Neutrófilo inmaduro", "Basófilo", "Blasto", "Eosinófilo", "Linfocito",
    "Monocito", "Neutrófilo", "Promielocito", "Mielocito", "Metamielocito",
}


@pytest.fixture
def auth_headers(client: TestClient) -> dict:
    credentials = {"email": "catalogo@lab.com", "password": "PasswordA123"}
    assert client.post("/auth/register", json=credentials).status_code == 201
    token = client.post("/auth/login", json=credentials).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_list_cell_classes_returns_all_model_classes(client: TestClient, auth_headers: dict) -> None:
    """
    DADO un usuario autenticado,
    CUANDO solicita el catálogo de clases celulares,
    ENTONCES recibe las 10 clases que detecta el modelo, ordenadas alfabéticamente.
    """
    response = client.get(CELL_CLASSES_URL, headers=auth_headers)

    assert response.status_code == 200
    names = [item["nombre"] for item in response.json()]
    assert set(names) == MODEL_CLASSES
    assert names[:3] == ["Basófilo", "Blasto", "Eosinófilo"]


def test_list_cell_classes_excludes_deactivated_classes(
    client: TestClient, auth_headers: dict, db_session: Session
) -> None:
    """
    DADO una clase celular dada de baja lógicamente,
    CUANDO se solicita el catálogo,
    ENTONCES esa clase no se ofrece para correcciones.
    """
    db_session.add(ClaseCelula(nombre="Clase obsoleta", fechaBaja=datetime.now(timezone.utc)))
    db_session.commit()

    response = client.get(CELL_CLASSES_URL, headers=auth_headers)

    assert "Clase obsoleta" not in [item["nombre"] for item in response.json()]


def test_list_cell_classes_requires_authentication(client: TestClient) -> None:
    """
    DADO un cliente sin token,
    CUANDO solicita el catálogo,
    ENTONCES se retorna HTTP 401.
    """
    response = client.get(CELL_CLASSES_URL)

    assert response.status_code == 401
