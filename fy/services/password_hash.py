from passlib.context import CryptContext


_password_context = CryptContext(schemes=["bcrypt"], deprecated="auto", bcrypt__rounds=12)


def hash_password(plain: str) -> str:
    return _password_context.hash(plain)


def verify_password(plain: str, hashed: str) -> bool:
    return _password_context.verify(plain, hashed)
