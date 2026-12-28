from fastapi.testclient import TestClient
from jwt_auth_lab import app
from unittest.mock import patch
from datetime import datetime, timedelta, timezone
import jwt

client = TestClient(app)

def test_valid_token():
    payload = {
        "sub": "1",
        "username": "Mary",
        "exp": datetime.now(timezone.utc) + timedelta(minutes=15),                                                            
    }

    SECRET_KEY = "dev-only-secret-key-at-least-32-bytes-long"

    token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")

    response = client.get("/me", headers={"Authorization": f"Bearer {token}"})

    data = response.json()

    assert response.status_code == 200

    assert data["user_id"] == "1"
    assert data["username"] == "Mary"
