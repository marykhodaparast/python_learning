from pwdlib import PasswordHash
from pwdlib.exceptions import (
    HashVerificationError,
    UnknownHashError,
)

password_hash = PasswordHash.recommended()

def register_user(password):
    return password_hash.hash(password)

def login_user(entered_password, stored_hash):
    try:
        return password_hash.verify(entered_password, stored_hash)
    except (HashVerificationError, UnknownHashError):
        return False
