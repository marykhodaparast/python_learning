import pytest
from fastapi.testclient import TestClient
from main import app
from database import Base, get_db, get_test_db, test_engine


@pytest.fixture
def setup_database():
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)

    app.dependency_overrides[get_db] = get_test_db

    yield

    app.dependency_overrides.pop(get_db, None)
    Base.metadata.drop_all(bind=test_engine)


client = TestClient(app)


def test_register_success(setup_database):
    new_user = {"username": "mary_test", "password": "strong_password_123"}
    response = client.post("/auth/register", json=new_user)

    assert response.status_code == 200

    data = response.json()

    assert data["id"] is not None
    assert data["username"] == "mary_test"

    assert "password" not in data
    assert "password_hash" not in data

    response2 = client.post("/auth/login", json=new_user)

    data2 = response2.json()

    assert response2.status_code == 200
    assert data2["username"] == "mary_test"


def test_login_wrong_password(setup_database):
    new_user = {"username": "mary_test", "password": "strong_password_123"}
    wrong_user = {"username": "mary_test", "password": "wrong_password_123"}

    response = client.post("/auth/register", json=new_user)

    assert response.status_code == 200

    response2 = client.post("/auth/login", json=wrong_user)

    assert response2.status_code == 401


def test_register_duplicate_username(setup_database):
    new_user = {"username": "mary_test", "password": "strong_password_123"}

    response = client.post("/auth/register", json=new_user)

    assert response.status_code == 200

    response2 = client.post("/auth/register", json=new_user)

    assert response2.status_code == 409


def test_register_short_password(setup_database):
    new_user = {"username": "mary_test", "password": "12345"}

    response = client.post("/auth/register", json=new_user)

    assert response.status_code == 422


@pytest.mark.parametrize(
    "username, password",
    [
        ("mary_test", "wrong_password"),
        ("wrong_user", "strong_password_123"),
        ("wrong_user", "wrong_password"),
    ],
)
def test_login_invalid_credentials(username, password, setup_database):
    new_user = {"username": "mary_test", "password": "strong_password_123"}
    response = client.post("/auth/register", json=new_user)
    assert response.status_code == 200

    login_data = {"username": username, "password": password}
    login_response = client.post("/auth/login", json=login_data)
    assert login_response.status_code == 401
