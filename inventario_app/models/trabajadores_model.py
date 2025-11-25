from typing import List, Dict, Optional
from .database import get_connection


class TrabajadoresModel:
    @staticmethod
    def create(nombre: str, documento: str, cargo: str = "") -> int:
        with get_connection() as conn:
            cur = conn.execute(
                "INSERT INTO trabajadores (nombre, documento, cargo) VALUES (?,?,?)",
                (nombre, documento, cargo),
            )
            return cur.lastrowid

    @staticmethod
    def get_all() -> List[Dict]:
        with get_connection() as conn:
            rows = conn.execute("SELECT * FROM trabajadores ORDER BY nombre ASC").fetchall()
            return [dict(r) for r in rows]

    @staticmethod
    def get_by_id(trabajador_id: int) -> Optional[Dict]:
        with get_connection() as conn:
            row = conn.execute("SELECT * FROM trabajadores WHERE id = ?", (trabajador_id,)).fetchone()
            return dict(row) if row else None

    @staticmethod
    def update(trabajador_id: int, nombre: str, documento: str, cargo: str) -> None:
        with get_connection() as conn:
            conn.execute(
                "UPDATE trabajadores SET nombre=?, documento=?, cargo=? WHERE id=?",
                (nombre, documento, cargo, trabajador_id),
            )

    @staticmethod
    def delete(trabajador_id: int) -> None:
        with get_connection() as conn:
            conn.execute("DELETE FROM trabajadores WHERE id = ?", (trabajador_id,))