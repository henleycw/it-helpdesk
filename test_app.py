
import os
import tempfile
import pytest

from app import app, init_db


@pytest.fixture
def client():
    database, database_path = tempfile.mkstemp()

    app.config["TESTING"] = True

    global DB_PATH
    import app as application
    application.DB_PATH = database_path

    with app.test_client() as test_client:
        init_db()
        yield test_client

    os.close(database)
    os.unlink(database_path)


def test_homepage_loads(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Dashboard" in response.data


def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json["status"] == "healthy"


def test_create_ticket(client):
    response = client.post("/tickets/new", data={
        "title": "Computer will not start",
        "requester": "Cord",
        "category": "Hardware",
        "priority": "High",
        "description": "My computer will not power on."
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Computer will not start" in response.data


def test_invalid_ticket(client):
    response = client.post("/tickets/new", data={
        "title": "",
        "requester": "Cord",
        "category": "Hardware",
        "priority": "High",
        "description": "Test description"
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Please complete every field." in response.data
