from dataclasses import asdict
from decimal import Decimal

from app.domain.entities.advice_profile import ADVICE_FIELDS, AdviceProfile
from app.infrastructure.security.payload_cipher import PayloadCipherError

# Bản 2 thêm `pending_what_if` (#114); bản 3 thêm `emergency_savings`, `existing_debt_months`, `earlier_what_if` (#143).
# Bản 1 và 2 (thiếu các khóa này) vẫn đọc được.
ADVICE_PROFILE_SCHEMA_VERSION = 3
_FIELDS_V3 = frozenset({"emergency_savings", "existing_debt_months"})
KEYS_V1 = frozenset((ADVICE_FIELDS - _FIELDS_V3) | {"status", "schema_version"})
KEYS_V2 = KEYS_V1 | {"pending_what_if"}
KEYS = KEYS_V2 | _FIELDS_V3 | {"earlier_what_if"}
_WHAT_IF_KEYS = ("pending_what_if", "earlier_what_if")
_DECIMAL_FIELDS = ("rate", "promo_rate")


def encode_advice_profile(profile: AdviceProfile) -> dict:
    payload = asdict(profile)
    payload["schema_version"] = ADVICE_PROFILE_SCHEMA_VERSION
    for name in _DECIMAL_FIELDS:
        if payload[name] is not None:
            payload[name] = str(payload[name])
    for name in _WHAT_IF_KEYS:
        if payload[name] is not None:
            payload[name] = {
                key: str(value) if isinstance(value, Decimal) else value for key, value in payload[name].items()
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
        expected = {1: KEYS_V1, 2: KEYS_V2, 3: KEYS}.get(payload.get("schema_version")) if isinstance(payload, dict) else None
        if expected is None or set(payload) != expected:
            raise ValueError("Invalid advice profile")
        values = dict(payload)
        values.pop("schema_version")
        for name in _DECIMAL_FIELDS:
            if values.get(name) is not None:
                values[name] = _decimal(values[name], name)
        for name in _WHAT_IF_KEYS:
            changes = values.get(name)
            if changes is not None:
                if not isinstance(changes, dict):
                    raise ValueError(f"Invalid stored {name}")
                values[name] = {
                    key: _decimal(value, key) if key in _DECIMAL_FIELDS else value for key, value in changes.items()
                }
        return AdviceProfile(**values)
    except (ValueError, TypeError, ArithmeticError) as exc:
        raise PayloadCipherError("Invalid advice profile") from exc
