import jwt
import bcrypt
from datetime import datetime, timedelta, timezone
from src.config import SECRET_KEY, ALGORITHM, TOKEN_EXPIRE_HOURS
from src.db.database import get_connection


def verificar_credenciales(username: str, password: str):
    with get_connection() as conn:
        row = conn.execute(
            "SELECT id, username, password_hash, rol FROM usuarios WHERE username = ?",
            (username,),
        ).fetchone()

    # Mismo mensaje siempre: no revelamos si el usuario existe o no
    if row is None or not bcrypt.checkpw(password.encode(), row["password_hash"].encode()):
        return None

    return dict(row)


def crear_token(user_id: int, username: str, rol: str) -> str:
    payload = {
        "sub": str(user_id),
        "username": username,
        "rol": rol,
        "exp": datetime.now(timezone.utc) + timedelta(hours=TOKEN_EXPIRE_HOURS),
        "iat": datetime.now(timezone.utc),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def verificar_token(token: str) -> dict:
    return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])