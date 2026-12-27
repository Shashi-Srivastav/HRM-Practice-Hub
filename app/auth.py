import hashlib, hmac, os, secrets

tokens: dict[str, str] = {}  # API tokens, cleared when the server restarts


def hash_password(password: str, salt: bytes | None = None) -> str:
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 100_000)
    return salt.hex() + ":" + digest.hex()


def check_password(password: str, stored: str) -> bool:
    salt = bytes.fromhex(stored.split(":")[0])
    return hmac.compare_digest(hash_password(password, salt), stored)


def new_token(username: str) -> str:
    token = secrets.token_hex(16)
    tokens[token] = username
    return token
