from dataclasses import asdict
from decimal import Decimal

from app.domain.entities.advice_profile import ADVICE_FIELDS, AdviceProfile
from app.infrastructure.security.payload_cipher import PayloadCipherError

# Bản 2 thêm `pending_what_if` (#114); bản 1 (không có khóa này) vẫn đọc được.
ADVICE_PROFILE_SCHEMA_VERSION = 2
KEYS_V1 = frozenset(ADVICE_FIELDS | {"status", "schema_version"})
KEYS = KEYS_V1 | {"pending_what_if"}
_DECIMAL_FIELDS = ("rate", "promo_rate")


def encode_advice_profile(profile: AdviceProfile) -> dict:
    payload = asdict(profile)
    payload["schema_version"] = ADVICE_PROFILE_SCHEMA_VERSION
    for name in _DECIMAL_FIELDS:
        if payload[name] is not None:
            payload[name] = str(payload[name])
    if payload["pending_what_if"] is not None:
        payload["pending_what_if"] = {
            key: str(value) if isinstance(value, Decimal) else value
            for key, value in payload["pending_what_if"].items()
        }
    return payload


def _decimal(value, name: str) -> Decimal:
    if not isinstance(value, str):
        raise ValueError(f"Invalid stored {name}")
    return Decimal(value)


def decode_advice_profile(profile: dict) -> AdviceProfile:
    payload = profile.get("advice_profile")
    if payload is None:
        return AdviceProfile()
    try:
        expected = {1: KEYS_V1, 2: KEYS}.get(payload.get("schema_version")) if isinstance(payload, dict) else None
        if expected is None or set(payload) != expected:
            raise ValueError("Invalid advice profile")
        values = dict(payload)
        values.pop("schema_version")
        for name in _DECIMAL_FIELDS:
            if values.get(name) is not None:
                values[name] = _decimal(values[name], name)
        pending = values.get("pending_what_if")
        if pending is not None:
            if not isinstance(pending, dict):
                raise ValueError("Invalid stored pending_what_if")
            values["pending_what_if"] = {
                key: _decimal(value, key) if key in _DECIMAL_FIELDS else value for key, value in pending.items()
            }
        return AdviceProfile(**values)
    except (ValueError, TypeError, ArithmeticError) as exc:
        raise PayloadCipherError("Invalid advice profile") from exc
