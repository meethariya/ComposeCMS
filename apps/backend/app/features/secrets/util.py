import hashlib
import hmac
import secrets


def generate_secret(length: int = 32) -> str:
    """Generate a cryptographically secure random secret."""
    return secrets.token_urlsafe(length)


def hash_secret(secret: str, pepper: str) -> str:
    """Hash a secret using HMAC-SHA256 and a server-side pepper."""
    if not secret or not pepper:
        raise ValueError("Secret and pepper are required.")

    return hmac.new(
        key=pepper.encode("utf-8"),
        msg=secret.encode("utf-8"),
        digestmod=hashlib.sha256,
    ).hexdigest()


def verify_secret(secret: str, stored_hash: str, pepper: str) -> bool:
    """Verify a secret against its stored hash."""
    if not secret or not stored_hash or not pepper:
        return False

    calculated_hash = hash_secret(secret, pepper)

    return hmac.compare_digest(calculated_hash, stored_hash)
