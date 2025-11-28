from models.database import db
from datetime import datetime

class ProyectosModel:

    def create(self, nombre, descripcion):
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        query = """
            INSERT INTO proyectos (nombre, descripcion, estado, fecha_creacion)
            VALUES (?, ?, 'ACTIVO', ?)
        """
        return db.execute_return_id(query, [nombre, descripcion, fecha])

    def get_all(self):
        query = "SELECT * FROM proyectos WHERE estado='ACTIVO'"
        return db.query_all(query)

    def get_by_id(self, proyecto_id):
        query = "SELECT * FROM proyectos WHERE id=?"
        return db.query_one(query, [proyecto_id])

    def update(self, proyecto_id, nombre, descripcion, estado):
        query = """
            UPDATE proyectos
            SET nombre=?, descripcion=?, estado=?
            WHERE id=?
        """
        db.execute(query, [nombre, descripcion, estado, proyecto_id], commit=True)

    def close_project(self, proyecto_id):
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        query = """
            UPDATE proyectos 
            SET estado='FINALIZADO', fecha_cierre=?
            WHERE id=?
        """
        db.execute(query, [fecha, proyecto_id], commit=True)

    def delete(self, proyecto_id):
        query = "UPDATE proyectos SET estado='INACTIVO' WHERE id=?"
        db.execute(query, [proyecto_id], commit=True)
