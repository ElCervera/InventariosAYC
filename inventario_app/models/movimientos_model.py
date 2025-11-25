from typing import List, Dict, Optional
from .database import get_connection


class MovimientosModel:
    @staticmethod
    def create(tipo: str, insumo_id: int, cantidad: int, proyecto_id: Optional[int] = None,
               trabajador_id: Optional[int] = None, observacion: str = "") -> int:
        with get_connection() as conn:
            cur = conn.execute(
                "INSERT INTO movimientos (tipo, insumo_id, proyecto_id, trabajador_id, cantidad, observacion) "
                "VALUES (?,?,?,?,?,?)",
                (tipo, insumo_id, proyecto_id, trabajador_id, cantidad, observacion),
            )
            return cur.lastrowid

    @staticmethod
    def get_all() -> List[Dict]:
        with get_connection() as conn:
            rows = conn.execute(
                "SELECT m.*, i.nombre AS insumo_nombre, p.nombre AS proyecto_nombre, t.nombre AS trabajador_nombre "
                "FROM movimientos m "
                "LEFT JOIN insumos i ON i.id = m.insumo_id "
                "LEFT JOIN proyectos p ON p.id = m.proyecto_id "
                "LEFT JOIN trabajadores t ON t.id = m.trabajador_id "
                "ORDER BY m.fecha DESC"
            ).fetchall()
            return [dict(r) for r in rows]

    @staticmethod
    def get_by_id(movimiento_id: int) -> Optional[Dict]:
        with get_connection() as conn:
            row = conn.execute("SELECT * FROM movimientos WHERE id = ?", (movimiento_id,)).fetchone()
            return dict(row) if row else None

    @staticmethod
    def delete(movimiento_id: int) -> None:
        with get_connection() as conn:
            conn.execute("DELETE FROM movimientos WHERE id = ?", (movimiento_id,))