from typing import List, Dict, Optional
from .database import get_connection


class InsumosModel:
    @staticmethod
    def create(nombre: str, descripcion: str, unidad: str, stock: int = 0, costo: float = 0.0) -> int:
        with get_connection() as conn:
            cur = conn.execute(
                "INSERT INTO insumos (nombre, descripcion, unidad, stock, costo) VALUES (?,?,?,?,?)",
                (nombre, descripcion, unidad, stock, costo),
            )
            return cur.lastrowid

    @staticmethod
    def get_all() -> List[Dict]:
        with get_connection() as conn:
            rows = conn.execute("SELECT * FROM insumos ORDER BY nombre ASC").fetchall()
            return [dict(r) for r in rows]

    @staticmethod
    def get_by_id(insumo_id: int) -> Optional[Dict]:
        with get_connection() as conn:
            row = conn.execute("SELECT * FROM insumos WHERE id = ?", (insumo_id,)).fetchone()
            return dict(row) if row else None

    @staticmethod
    def update(insumo_id: int, nombre: str, descripcion: str, unidad: str, stock: int, costo: float) -> None:
        with get_connection() as conn:
            conn.execute(
                "UPDATE insumos SET nombre=?, descripcion=?, unidad=?, stock=?, costo=? WHERE id=?",
                (nombre, descripcion, unidad, stock, costo, insumo_id),
            )

    @staticmethod
    def delete(insumo_id: int) -> None:
        with get_connection() as conn:
            conn.execute("DELETE FROM insumos WHERE id = ?", (insumo_id,))