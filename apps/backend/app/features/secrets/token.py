import base64
import binascii
import hashlib
import hmac
import json
import time
from typing import Any

from app.core.exceptions import ValidationError

EDITOR_TOKEN_PURPOSE = "composecms:editor"


def _encode(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).rstrip(b"=").decode("ascii")


def _decode(value: str) -> bytes:
    padding = "=" * (-len(value) % 4)
    return base64.b64decode(
        value + padding,
        altchars=b"-_",
        validate=True,
    )


def create_editor_token(
    signing_secret: str,
    audience: str,
    expires_in: int = 60,
) -> str:
    """Create a short-lived signed editor token."""
    if not signing_secret:
        raise ValidationError("Signing secret is required.")

    if not audience:
        raise ValidationError("Token audience is required.")

    if expires_in <= 0:
        raise ValidationError("Token expiry must be positive.")

    payload = {
        "purpose": EDITOR_TOKEN_PURPOSE,
        "aud": audience,
        "exp": int(time.time()) + expires_in,
    }

    encoded_payload = _encode(json.dumps(payload, separators=(",", ":")).encode("utf-8"))

    signature = hmac.new(
        signing_secret.encode("utf-8"),
        encoded_payload.encode("ascii"),
        hashlib.sha256,
    ).digest()

    return f"{encoded_payload}.{_encode(signature)}"


def verify_editor_token(
    token: str,
    signing_secret: str,
    audience: str,
) -> bool:
    """Verify an editor token's signature, purpose and expiry."""
    if not token or not signing_secret or not audience:
        return False

    try:
        encoded_payload, encoded_signature = token.split(".")

        expected_signature = hmac.new(
            signing_secret.encode("utf-8"),
            encoded_payload.encode("ascii"),
            hashlib.sha256,
        ).digest()

        supplied_signature = _decode(encoded_signature)

        if not hmac.compare_digest(expected_signature, supplied_signature):
            return False

        payload: Any = json.loads(_decode(encoded_payload))

        if not isinstance(payload, dict):
            return False

        expires_at = payload.get("exp")

        return (
            payload.get("purpose") == EDITOR_TOKEN_PURPOSE
            and payload.get("aud") == audience
            and type(expires_at) is int
            and expires_at > int(time.time())
        )

    except ValidationError, TypeError, AttributeError, binascii.Error:
        return False
