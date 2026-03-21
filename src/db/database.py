import sqlite3
from src.db.models import CREATE_LIBROS, CREATE_USUARIOS, ADMIN_DEFAULT_PASSWORD
import bcrypt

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

    if not existe:
        # Hasheamos la contraseña hardcodeada antes de guardarla
        hashed = bcrypt.hashpw(
            ADMIN_DEFAULT_PASSWORD.encode(), bcrypt.gensalt()
        ).decode()
        conn.execute(
            "INSERT INTO usuarios (username, password_hash, rol) VALUES (?, ?, ?)",
            ("admin", hashed, "admin"),
        )
        conn.commit()