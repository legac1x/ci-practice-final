import pytest
from fastapi.testclient import TestClient

from main import create_app


@pytest.fixture
def client():
    # Каждый тест получает отдельное приложение с пустым хранилищем.
    with TestClient(create_app()) as test_client:
        yield test_client


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_and_get_item(client):
    payload = {"name": "Keyboard", "price": 1500.0}
    response = client.post("/items", json=payload)
    assert response.status_code == 201
    item = response.json()
    assert item == {"id": 1, **payload}

    response = client.get(f"/items/{item['id']}")
    assert response.status_code == 200
    assert response.json() == item


def test_items_have_unique_ids(client):
    first = client.post("/items", json={"name": "Mouse", "price": 500}).json()
    second = client.post("/items", json={"name": "Monitor", "price": 9000}).json()
    assert first["id"] != second["id"]
    assert client.get(f"/items/{first['id']}").json() == first
    assert client.get(f"/items/{second['id']}").json() == second


def test_missing_item(client):
    response = client.get("/items/999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Item not found"}


@pytest.mark.parametrize("payload", [
    {"name": "", "price": 10},
    {"name": "   ", "price": 10},
    {"name": "x" * 101, "price": 10},
    {"name": "Mouse", "price": 0},
    {"name": "Mouse", "price": -10},
    {"name": "Mouse", "price": "invalid"},
    {"name": "Mouse"},
    {"price": 10},
])
def test_invalid_item(client, payload):
    assert client.post("/items", json=payload).status_code == 422
    assert client.get("/items/1").status_code == 404


@pytest.mark.parametrize("item_id", ["abc", "0", "-1"])
def test_invalid_id(client, item_id):
    assert client.get(f"/items/{item_id}").status_code == 422
