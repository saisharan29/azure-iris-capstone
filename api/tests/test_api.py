import pytest
from fastapi.testclient import TestClient
from api.main import app


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


def test_predict(client):
    response = client.post("/predict", json={"features": [5.1, 3.5, 1.4, 0.2]})
    assert response.status_code == 200
    assert response.json()["prediction"] == "setosa"
    assert 0 <= response.json()["confidence"] <= 1
    assert response.json()["durationMs"] < 1000


@pytest.mark.parametrize("body", [{"features": [1]}, {"features": [-1, 2, 3, 4]},
                                       {"features": [1, 2, 3, 4], "extra": True}, {"features": [1, 2, 3, 21]}])
def test_invalid(client, body):
    assert client.post("/predict", json=body).status_code == 422


def test_missing_body(client):
    assert client.post("/predict").status_code == 422


def test_operational_endpoints(client):
    assert client.get("/health").json()["status"] == "ok"
    assert client.get("/version").json()["model_version"] == "1.0.0"
    before = client.get("/metrics").json()["calls"]
    client.post("/predict", json={"features": [5, 3, 1, 0.2]})
    assert client.get("/metrics").json()["calls"] == before + 1
