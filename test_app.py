import os
import tempfile
import pytest
from app import create_app, db

@pytest.fixture()
def client():
    fd, path = tempfile.mkstemp(suffix=".db")
    app = create_app()
    app.config.update(TESTING=True, SQLALCHEMY_DATABASE_URI=f"sqlite:///{path}")
    with app.app_context():
        db.drop_all()
        db.create_all()
    with app.test_client() as client:
        yield client
    os.close(fd)
    os.unlink(path)

def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json["status"] == "healthy"

def test_add_student(client):
    response = client.post("/students", data={
        "name": "Test Student", "email": "test@example.com",
        "course": "B.Tech CSE", "year": "2"
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b"Test Student" in response.data
