from fastapi.testclient import TestClient
from fastapi import HTTPException
from unittest.mock import patch, AsyncMock

from main import app

client = TestClient(app)


def test_get_external_user_success():
    mock_user = {"id": 1, "name": "Leanne Graham", "username": "Bret"}

    with patch("main.fetch_user", new_callable=AsyncMock) as mock_fetch:
        mock_fetch.return_value = mock_user

        response = client.get("/external-users/1")

        assert response.status_code == 200
        assert response.json() == mock_user


def test_get_external_user_external_api_error():

    with patch("main.fetch_user", new_callable=AsyncMock) as mock_fetch:
        mock_fetch.side_effect = HTTPException(
            status_code=502, detail="External API returned an error"
        )

        response = client.get("/external-users/1")

        assert response.status_code == 502
        assert response.json() == {"detail": "External API returned an error"}
