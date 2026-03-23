import subprocess
from src.db.database import get_connection


def obtener_todos():
    with get_connection() as conn:
        rows = conn.execute("SELECT id, titulo, autor, anio FROM libros").fetchall()
        return [dict(r) for r in rows]


def obtener_por_id(libro_id: int):
    with get_connection() as conn:
        row = conn.execute(
            "SELECT id, titulo, autor, anio FROM libros WHERE id = ?", (libro_id,)
        ).fetchone()
        return dict(row) if row else None


def crear(titulo: str, autor: str, anio):
    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO libros (titulo, autor, anio) VALUES (?, ?, ?)",
            (titulo, autor, anio),
        )
        conn.commit()
        return cursor.lastrowid


def eliminar(libro_id: int) -> bool:
    with get_connection() as conn:
        result = conn.execute("DELETE FROM libros WHERE id = ?", (libro_id,))
        conn.commit()
        return result.rowcount > 0


def buscar_por_autor(autor: str):
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, titulo, autor, anio FROM libros WHERE autor = ?",
            (autor,),
        ).fetchall()
        return [dict(r) for r in rows]


def exportar_reporte(formato: str):
    # CORREGIDO: lista de argumentos sin shell=True — imposible RCE
    subprocess.run(
        ["echo", "Exportando reporte en formato", formato],
        shell=False,
        check=True,
    )