from dataclasses import asdict
from decimal import Decimal

from app.domain.entities.advice_profile import ADVICE_FIELDS, AdviceProfile
from app.infrastructure.security.payload_cipher import PayloadCipherError

ADVICE_PROFILE_SCHEMA_VERSION = 1
KEYS = frozenset(ADVICE_FIELDS | {"status", "schema_version"})


def encode_advice_profile(profile: AdviceProfile) -> dict:
    payload = asdict(profile)
    payload["schema_version"] = ADVICE_PROFILE_SCHEMA_VERSION
    for name in ("rate", "promo_rate"):
        if payload[name] is not None:
            payload[name] = str(payload[name])
    return payload


def decode_advice_profile(profile: dict) -> AdviceProfile:
    payload = profile.get("advice_profile")
    if payload is None:
        return AdviceProfile()
    try:
        if (
            not isinstance(payload, dict)
            or payload.get("schema_version") != ADVICE_PROFILE_SCHEMA_VERSION
            or set(payload) != KEYS
        ):
            raise ValueError("Invalid advice profile")
        values = dict(payload)
        values.pop("schema_version")
        for name in ("rate", "promo_rate"):
            if values.get(name) is not None:
                if not isinstance(values[name], str):
                    raise ValueError(f"Invalid stored {name}")
                values[name] = Decimal(values[name])
        return AdviceProfile(**values)
    except (ValueError, TypeError, ArithmeticError) as exc:
        raise PayloadCipherError("Invalid advice profile") from exc
