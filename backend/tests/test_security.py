from fastapi.testclient import TestClient
from app.main import app

def test_invalid_token():
    with TestClient(app) as client:
        assert client.get("/applications", headers={"Authorization": "Bearer invalid"}).status_code == 401

def test_auth_rate_limit():
    with TestClient(app) as client:
        for _ in range(10):
            assert client.post("/auth/login", json={"email": "missing@example.com", "password": "not-a-password"}).status_code == 401
        assert client.post("/auth/login", json={"email": "missing@example.com", "password": "not-a-password"}).status_code == 429
