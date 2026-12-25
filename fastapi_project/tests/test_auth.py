from fastapi.testclient import TestClient
from auth_lab import app

client = TestClient(app)

def test_mary_login():
    response = client.get("/me", headers={"Authorization": "Bearer mary_token_123"})

    assert response.status_code == 200

    assert response.json() == {"username": {"id": 1, "username": "Mary"}}


def test_sara_login():
    response = client.get("/me", headers={"Authorization": "Bearer sara_token_456"})

    assert response.status_code == 200
    assert response.json() == {"username": {"id": 2, "username": "Sara"}}


def test_invalid_token():
    response = client.get("/me", headers={"Authorization": "Bearer wrong_token"}) 
    
    assert response.status_code == 401
    
    assert response.json() == {"detail": "Invalid token"}
