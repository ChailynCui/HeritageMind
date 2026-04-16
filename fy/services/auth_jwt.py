from __future__ import annotations

from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt

from config import auth_conf


def create_access_token(*, user_id: int) -> str:
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=auth_conf.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    payload = {"sub": str(user_id), "exp": expire}
    return jwt.encode(
        payload,
        auth_conf.JWT_SECRET,
        algorithm=auth_conf.JWT_ALGORITHM,
    )


def decode_access_token(token: str) -> int:
    try:
        payload = jwt.decode(
            token,
            auth_conf.JWT_SECRET,
            algorithms=[auth_conf.JWT_ALGORITHM],
        )
        sub = payload.get("sub")
        if sub is None:
            raise JWTError("missing sub")
        return int(sub)
    except (JWTError, ValueError) as e:
        raise ValueError("invalid token") from e
