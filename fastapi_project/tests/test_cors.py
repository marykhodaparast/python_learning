from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_cors_allowed_origin():
    response = client.get("/", headers={"Origin": "http://localhost:5173"})

    # 1. Check status code is 200
    assert response.status_code == 200
    # 2. Check Access-Control-Allow-Origin header
    assert response.headers.get("Access-Control-Allow-Origin") == "http://localhost:5173"

def test_cors_disallowed_origin():
    response = client.get("/", headers={"Origin": "http://evil-site.com"})
    
    assert response.status_code == 200
    
    assert response.headers.get("Access-Control-Allow-Origin") is None

def test_preflight():
    response = client.options(
        "/",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "DELETE",
            "Access-Control-Request-Headers": "Authorization",
        },
    )

    assert response.status_code == 200  

    assert response.headers.get("Access-Control-Allow-Origin") == "http://localhost:5173"

    assert "DELETE" in response.headers.get("Access-Control-Allow-Methods") 

    assert (
        "authorization"
        in response.headers.get("Access-Control-Allow-Headers", "").lower()
    )
