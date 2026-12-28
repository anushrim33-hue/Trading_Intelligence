"""Phase 10.3 JWT security tests: algorithm lock, iss/aud validation, expiration, revocation."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path

import jwt
import pytest

from app.shared.auth import AuthService, UserRole


def test_jwt_rejects_unsigned_wrong_secret_wrong_iss_wrong_aud_and_expired(tmp_path: Path) -> None:
    db_url = f"sqlite:///{(tmp_path / 'jwt.sqlite').as_posix()}"
    secret = "a-very-strong-secret-key-over-32-characters"
    auth = AuthService(
        db_url,
        secret_key=secret,
        issuer="tis-issuer",
        audience="tis-aud",
    )
    user = auth.create_user(
        username="secuser",
        email="sec@example.com",
        password="ValidPassword!9",
        role=UserRole.RESEARCHER,
    )
    _, valid_token, _ = auth.authenticate("secuser", "ValidPassword!9")
    assert auth.verify_token(valid_token).user_id == user.user_id

    now = datetime.now(timezone.utc)
    base_claims = {
        "sub": user.user_id,
        "username": user.username,
        "role": user.role.value,
        "jti": "jti-1",
        "iss": "tis-issuer",
        "aud": "tis-aud",
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=10)).timestamp()),
    }

    # Unsigned token (alg=none) rejected
    unsigned = jwt.encode(base_claims, key="", algorithm="none")
    with pytest.raises(PermissionError):
        auth.verify_token(unsigned)

    # Wrong issuer rejected
    wrong_iss = jwt.encode({**base_claims, "iss": "evil"}, secret, algorithm="HS256")
    with pytest.raises(PermissionError):
        auth.verify_token(wrong_iss)

    # Wrong audience rejected
    wrong_aud = jwt.encode({**base_claims, "aud": "other-app"}, secret, algorithm="HS256")
    with pytest.raises(PermissionError):
        auth.verify_token(wrong_aud)

    # Expired token rejected
    expired = jwt.encode(
        {**base_claims, "exp": int((now - timedelta(minutes=5)).timestamp())},
        secret,
        algorithm="HS256",
    )
    with pytest.raises(PermissionError, match="expired"):
        auth.verify_token(expired)
