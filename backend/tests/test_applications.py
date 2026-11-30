import os
os.environ.setdefault("DATABASE_URL", "sqlite:///./test-careerpilot.db")
os.environ.setdefault("APP_SECRET", "test-only-secret-not-for-production-123")
from fastapi.testclient import TestClient
from app.main import app
from app.db import Base, engine

def test_application_lifecycle_and_isolation():
    Base.metadata.drop_all(engine)
    with TestClient(app) as client:
        assert client.get("/applications").status_code == 401
        def register(email):
            response = client.post("/auth/register", json={"email": email, "password": "test-password-123"})
            assert response.status_code == 201
            return {"Authorization": "Bearer " + response.json()["access_token"]}
        a = register("a@example.com")
        b = register("b@example.com")
        payload = {"company": "Example", "position": "Developer", "status": "Applied", "applied_on": "2026-01-01", "notes": ""}
        response = client.post("/applications", json=payload, headers=a)
        assert response.status_code == 201
        item = response.json()
        path = "/applications/" + str(item["id"])
        assert client.get("/applications", headers=b).json() == []
        assert client.put(path, json=payload, headers=b).status_code == 404
        assert client.delete(path, headers=b).status_code == 404
        assert client.put(path, json={**payload, "status": "Offer"}, headers=a).json()["status"] == "Offer"
        assert client.delete(path, headers=a).status_code == 204
        assert client.get("/applications", headers=a).json() == []
