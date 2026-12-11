from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_home_page():
    response = client.get("/")
    assert response.status_code == 200


def test_health_check():
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.text == "ok"


def test_nonexistent_page():
    response = client.get("/this-page-does-not-exist")
    assert response.status_code == 404