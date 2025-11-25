from typing import List, Dict, Optional
from .database import get_connection


class ProyectosModel:
    @staticmethod
    def create(nombre: str, codigo: str, descripcion: str = "") -> int:
        with get_connection() as conn:
            cur = conn.execute(
                "INSERT INTO proyectos (nombre, codigo, descripcion) VALUES (?,?,?)",
                (nombre, codigo, descripcion),
            )
            return cur.lastrowid

    @staticmethod
    def get_all() -> List[Dict]:
        with get_connection() as conn:
            rows = conn.execute("SELECT * FROM proyectos ORDER BY nombre ASC").fetchall()
            return [dict(r) for r in rows]

    @staticmethod
    def get_by_id(proyecto_id: int) -> Optional[Dict]:
        with get_connection() as conn:
            row = conn.execute("SELECT * FROM proyectos WHERE id = ?", (proyecto_id,)).fetchone()
            return dict(row) if row else None

    @staticmethod
    def update(proyecto_id: int, nombre: str, codigo: str, descripcion: str) -> None:
        with get_connection() as conn:
            conn.execute(
                "UPDATE proyectos SET nombre=?, codigo=?, descripcion=? WHERE id=?",
                (nombre, codigo, descripcion, proyecto_id),
            )

    @staticmethod
    def delete(proyecto_id: int) -> None:
        with get_connection() as conn:
            conn.execute("DELETE FROM proyectos WHERE id = ?", (proyecto_id,))