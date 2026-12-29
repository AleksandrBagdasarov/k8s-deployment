from fastapi.testclient import TestClient

from src.main import app


client = TestClient(app)


def test_root_returns_green_color() -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {"message": "hello world!", "color": "green"}


def test_health_check_returns_ok() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
