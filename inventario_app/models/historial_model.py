from models.database import db
from datetime import datetime

class HistorialModel:

    def registrar(self, insumo_id, stock_anterior, stock_nuevo, tipo):
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        query = """
            INSERT INTO historial_stock
            (insumo_id, stock_anterior, stock_nuevo, fecha, tipo)
            VALUES (?, ?, ?, ?, ?)
        """
        db.execute(query, [insumo_id, stock_anterior, stock_nuevo, fecha, tipo], commit=True)

    def get_by_insumo(self, insumo_id):
        query = "SELECT * FROM historial_stock WHERE insumo_id=?"
        return db.query_all(query, [insumo_id])
