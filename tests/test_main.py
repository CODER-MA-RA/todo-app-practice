from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_and_delete_todo():
    created = client.post("/todos", json={"title": "Study for ESOF401"})
    assert created.status_code == 201
    todo_id = created.json()["id"]

    deleted = client.delete(f"/todos/{todo_id}")
    assert deleted.status_code == 200


def test_delete_missing_todo_returns_404():
    response = client.delete("/todos/9999")
    assert response.status_code == 404
