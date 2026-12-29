import pytest
from password_hashing_lab import register_user, login_user
from pydantic import ValidationError
from schemas.user import UserRegister


def test_valid_auth():
    stored_hash = register_user("Mary123456")
    login_result = login_user("Mary123456", stored_hash)

    assert login_result is True


def test_invalid_auth():
    stored_hash = register_user("Mary123456")
    login_result = login_user("Wrong123", stored_hash)

    assert login_result is False


def test_invalid_hash():
    result = login_user("Mary123456", "not-a-valid-hash")

    assert result is False


def test_user_register_valid_password():
    user_data = UserRegister(username="Mary", password="Mary123456")
    assert user_data.username == "Mary"


def test_user_register_invalid_password():
    with pytest.raises(ValidationError):
        user_data = UserRegister(username="Mary", password="12345")
