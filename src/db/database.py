import os
import sqlite3
import bcrypt
from src.db.models import CREATE_LIBROS, CREATE_USUARIOS

DATABASE_PATH = "biblioteca.db"


def get_connection():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def inicializar_db():
    with get_connection() as conn:
        conn.execute(CREATE_LIBROS)
        conn.execute(CREATE_USUARIOS)
        conn.commit()
        _crear_admin_si_no_existe(conn)


def _crear_admin_si_no_existe(conn):
    existe = conn.execute(
        "SELECT id FROM usuarios WHERE username = 'admin'"
    ).fetchone()

    if existe:
        return

    password = os.environ.get("ADMIN_INITIAL_PASSWORD")
    if not password:
        print(
            "WARNING: ADMIN_INITIAL_PASSWORD no definida. "
            "Usuario admin no creado. Defínela en .env para crear el admin inicial."
        )
        return

    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    conn.execute(
        "INSERT INTO usuarios (username, password_hash, rol) VALUES (?, ?, ?)",
        ("admin", hashed, "admin"),
    )
    conn.commit()
    print("INFO: Usuario admin creado correctamente.")