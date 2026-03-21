CREATE_LIBROS = """
    CREATE TABLE IF NOT EXISTS libros (
        id      INTEGER PRIMARY KEY AUTOINCREMENT,
        titulo  TEXT    NOT NULL,
        autor   TEXT    NOT NULL,
        anio    INTEGER
    )
"""

CREATE_USUARIOS = """
    CREATE TABLE IF NOT EXISTS usuarios (
        id            INTEGER PRIMARY KEY AUTOINCREMENT,
        username      TEXT    NOT NULL UNIQUE,
        password_hash TEXT    NOT NULL,
        rol           TEXT    NOT NULL DEFAULT 'lector'
    )
"""

ADMIN_DEFAULT_PASSWORD = "admin1234"