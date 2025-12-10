import importlib
from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

import routers.v1.phones
from app.main import app

# 1. Создаем мок Redis
mock_redis = AsyncMock()
mock_redis.ping.return_value = True
mock_redis.get.return_value = None
mock_redis.exists.return_value = False
mock_redis.set.return_value = True
mock_redis.aclose.return_value = None

with patch("redis.asyncio.from_url", return_value=mock_redis):
    app.state.redis = mock_redis
    # Реимпортируем модуль, чтобы он увидел мок
    importlib.reload(routers.v1.phones)

client = TestClient(app)


def test_get_record():
    mock_redis.reset_mock()
    mock_redis.get.return_value = "Some Address"

    response = client.get("/v1/phones/1234567890")

    assert response.status_code == 200
    assert response.json() == {"address": "Some Address"}


def test_get_record_not_found():
    mock_redis.reset_mock()
    mock_redis.get.return_value = None

    response = client.get("/v1/phones/1234567890")

    assert response.status_code == 404


def test_create_new_record():
    mock_redis.reset_mock()
    mock_redis.exists.return_value = False

    response = client.post(
        "/v1/phones/", json={"phone": "1234567890", "address": "Some Address"}
    )

    assert response.status_code == 201


def test_create_new_record_exists():
    mock_redis.reset_mock()
    mock_redis.exists.return_value = True
    response = client.post("/v1/phones", json={"phone": "1234567890", "address": ""})

    assert response.status_code == 409


def test_create_new_record_empty_address():
    mock_redis.reset_mock()
    mock_redis.exists.return_value = False

    response = client.post("/v1/phones", json={"phone": "1234567890", "address": ""})

    assert response.status_code == 400


def test_update_record():
    mock_redis.reset_mock()
    mock_redis.exists.return_value = True

    response = client.put(
        "/v1/phones/1234567890", json={"phone": "1234567890", "address": "Some Address"}
    )

    assert response.status_code == 200


def test_update_record_not_exists():
    mock_redis.reset_mock()
    mock_redis.exists.return_value = False

    response = client.put(
        "/v1/phones/1234567890", json={"phone": "1234567890", "address": "Some Address"}
    )

    assert response.status_code == 404


def test_delete_record_not_found():
    mock_redis.reset_mock()
    mock_redis.delete.return_value = 0

    response = client.delete("/v1/phones/1234567890")

    assert response.status_code == 404


def test_delete_record():
    mock_redis.reset_mock()
    mock_redis.delete.return_value = 1

    response = client.delete("/v1/phones/1234567890")

    assert response.status_code == 204
