from models.database import db
from models.items_model import ItemsModel
from models.historial_model import HistorialModel
from datetime import datetime

class MovimientosModel:

    def __init__(self):
        self.items_model = ItemsModel()
        self.historial = HistorialModel()

    # ----------------------------------------------------
    # ENTRADAS
    # ----------------------------------------------------
    def crear_entrada(self, item_id, cantidad, observaciones=""):
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Registrar movimiento
        query = """
            INSERT INTO movimientos
            (tipo, item_id, cantidad, fecha, observaciones)
            VALUES ('ENTRADA', ?, ?, ?, ?)
        """
        db.execute(query, [item_id, cantidad, fecha, observaciones], commit=True)

        # Actualizar stock
        item = self.items_model.get_by_id(item_id)
        nuevo_stock = item[5] + cantidad  # columna 5 = stock
        self.historial.registrar(item_id, item[5], nuevo_stock, "ENTRADA")
        self.items_model.update_stock(item_id, nuevo_stock)

    # ----------------------------------------------------
    # SALIDAS
    # ----------------------------------------------------
    def crear_salida(self, item_id, proyecto_id, trabajador_id, cantidad, observaciones=""):
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Registrar movimiento
        query = """
            INSERT INTO movimientos
            (tipo, item_id, proyecto_id, trabajador_id, cantidad, fecha, observaciones)
            VALUES ('SALIDA', ?, ?, ?, ?, ?, ?)
        """
        db.execute(query, [item_id, proyecto_id, trabajador_id, cantidad, fecha, observaciones], commit=True)

        # Actualizar stock y gastados
        item = self.items_model.get_by_id(item_id)
        nuevo_stock = item[5] - cantidad
        self.historial.registrar(item_id, item[5], nuevo_stock, "SALIDA")
        self.items_model.update_stock(item_id, nuevo_stock)
        self.items_model.add_gastados(item_id, cantidad)    

    # ----------------------------------------------------
    # DEVOLUCIONES
    # ----------------------------------------------------
    def crear_devolucion(self, item_id, proyecto_id, trabajador_id, cantidad, observaciones=""):        
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        query = """
            INSERT INTO movimientos
            (tipo, item_id, proyecto_id, trabajador_id, cantidad, fecha, observaciones)
            VALUES ('DEVOLUCION', ?, ?, ?, ?, ?, ?)
        """
        db.execute(query, [item_id, proyecto_id, trabajador_id, cantidad, fecha, observaciones], commit=True)

        # Ajustar stock
        item = self.items_model.get_by_id(item_id)
        nuevo_stock = item[5] + cantidad
        self.historial.registrar(item_id, item[5], nuevo_stock, "DEVOLUCION")
        self.items_model.update_stock(item_id, nuevo_stock)

    # ----------------------------------------------------
    # CONSULTAS
    # ----------------------------------------------------
    def get_all(self):
        query = "SELECT * FROM movimientos ORDER BY fecha DESC"
        return db.query_all(query)

    def get_by_item(self, item_id):
        query = "SELECT * FROM movimientos WHERE item_id=? ORDER BY fecha DESC"
        return db.query_all(query, [item_id])

    def get_recent(self, limit=30):
        query = "SELECT * FROM movimientos ORDER BY fecha DESC LIMIT ?"
        return db.query_all(query, [limit])

    def count_pending_devoluciones(self):
        query = """
            SELECT IFNULL(SUM(ci.cantidad - ci.cantidad_devuelta), 0)
            FROM comprobante_items ci
            JOIN comprobantes c ON ci.comprobante_id = c.id
            WHERE c.tipo = 'SALIDA' AND ci.cantidad_devuelta < ci.cantidad
        """
        result = db.query_one(query)
        return result[0] if result else 0

    def get_last(self, limit=10):
        query = """
            SELECT
                m.tipo,
                c.numero,
                m.fecha,
                p.nombre AS proyecto_nombre,
                t.nombre AS trabajador_nombre,
                GROUP_CONCAT(i.descripcion || ' (' || ci.cantidad || ')') AS items_description
            FROM movimientos m
            LEFT JOIN comprobantes c ON m.comprobante_id = c.id
            LEFT JOIN proyectos p ON m.proyecto_id = p.id
            LEFT JOIN trabajadores t ON m.trabajador_id = t.id
            LEFT JOIN comprobante_items ci ON c.id = ci.comprobante_id
            LEFT JOIN items i ON ci.item_id = i.item_id
            GROUP BY m.id
            ORDER BY m.fecha DESC
            LIMIT ?
        """
        return db.query_all(query, [limit])
