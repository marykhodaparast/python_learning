from fastapi.testclient import TestClient
from unittest.mock import patch

from main import app

client = TestClient(app)

def test_create_order():
    with patch("main.send_sms") as mock_sms:
        # 1. Send POST request to /orders
        response = client.post("/orders")

        # 2. Check status code
        assert response.status_code == 200
        # 3. Check response JSON
        assert response.json() == {"message": "Order created successfully"}
        # 4. Check send_sms was called once
        mock_sms.assert_called_once_with("09123456789")
