import base64
import hashlib
import hmac
import json
from typing import Any


def encode_cursor(payload: dict[str, Any], secret: str) -> str:
    data = json.dumps(
        payload,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")

    signature = hmac.new(
        secret.encode("utf-8"),
        data,
        hashlib.sha256,
    ).digest()

    return base64.urlsafe_b64encode(data + signature).decode("ascii")


def decode_cursor(cursor: str, secret: str) -> dict[str, Any]:
    try:
        if len(cursor) > 4096:
            raise ValueError("Cursor is too large")

        decoded = base64.b64decode(
            cursor.encode("ascii"),
            altchars=b"-_",
            validate=True,
        )

        if len(decoded) <= 32:
            raise ValueError("Invalid cursor")

        data = decoded[:-32]
        signature = decoded[-32:]

        expected_signature = hmac.new(
            secret.encode("utf-8"),
            data,
            hashlib.sha256,
        ).digest()

        if not hmac.compare_digest(signature, expected_signature):
            raise ValueError("Invalid cursor signature")

        payload = json.loads(data)

        if not isinstance(payload, dict):
            raise ValueError("Invalid cursor payload")

        return payload

    except (
        ValueError,
        TypeError,
        UnicodeError,
        json.JSONDecodeError,
    ) as exc:
        raise ValueError("Invalid pagination cursor") from exc
