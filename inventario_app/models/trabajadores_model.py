from models.database import db
from datetime import datetime

class TrabajadoresModel:

    def create(self, nombre, cargo):
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        query = """
            INSERT INTO trabajadores (nombre, cargo, estado, fecha_registro)
            VALUES (?, ?, 'ACTIVO', ?)
        """
        return db.execute_return_id(query, [nombre, cargo, fecha])

    def get_all(self):
        query = "SELECT * FROM trabajadores WHERE estado='ACTIVO'"
        return db.query_all(query)

    def get_by_id(self, trabajador_id):
        query = "SELECT * FROM trabajadores WHERE id=?"
        return db.query_one(query, [trabajador_id])

    def update(self, trabajador_id, nombre, cargo, estado):
        query = """
            UPDATE trabajadores
            SET nombre=?, cargo=?, estado=?
            WHERE id=?
        """
        db.execute(query, [nombre, cargo, estado, trabajador_id], commit=True)

    def delete(self, trabajador_id):
        query = "UPDATE trabajadores SET estado='INACTIVO' WHERE id=?"
        db.execute(query, [trabajador_id], commit=True)
