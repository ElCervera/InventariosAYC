# inventario_app/models/items_model.py
from models.database import db
from datetime import datetime

class ItemsModel:
    def __init__(self):
        self.db = db

    def create(self, descripcion, tipo, categoria=None, es_consumible=0,
               ubicacion=None, stock=0, stock_min=0, marca=None, modelo=None,
               referencia=None, observaciones=None, codigo=None):
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        query = """
            INSERT INTO items (codigo, tipo, descripcion, categoria, es_consumible,
                               ubicacion, stock, stock_min, gastados, marca, modelo,
                               referencia, observaciones, fecha_registro, activo)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0, ?, ?, ?, ?, ?, 1)
        """
        new_id = self.db.execute_return_id(query, [codigo, tipo, descripcion, categoria, es_consumible,
                                                   ubicacion, stock, stock_min, marca, modelo, referencia, observaciones, fecha])
        return new_id

    def get_all(self, filtro_tipo=None, activo_only=True):
        q = "SELECT * FROM items WHERE 1=1"
        params = []
        if filtro_tipo:
            q += " AND tipo=?"
            params.append(filtro_tipo)
        if activo_only:
            q += " AND activo=1"
        return self.db.query_all(q, params)

    def get_by_id(self, item_id):
        # CORREGIDO: cambiar "id" por "item_id"
        return self.db.query_one("SELECT * FROM items WHERE item_id=?", [item_id])

    def search(self, term, limit=50):
        term_like = f"%{term}%"
        # CORREGIDO: cambiar "id" por "item_id" (aunque aquí no se usa WHERE id)
        return self.db.query_all("SELECT * FROM items WHERE (descripcion LIKE ? OR codigo LIKE ?) AND activo=1 LIMIT ?", [term_like, term_like, limit])

    def update_stock(self, item_id, nuevo_stock):
        # CORREGIDO: cambiar "id" por "item_id"
        self.db.execute("UPDATE items SET stock=? WHERE item_id=?", [nuevo_stock, item_id], commit=True)

    def add_gastados(self, item_id, cantidad):
        # CORREGIDO: cambiar "id" por "item_id"
        self.db.execute("UPDATE items SET gastados = gastados + ? WHERE item_id=?", [cantidad, item_id], commit=True)

    def update(self, item_id, **kwargs):
        # CORREGIDO: cambiar "id" por "item_id"
        fields = []
        params = []
        for k, v in kwargs.items():
            fields.append(f"{k}=?")
            params.append(v)
        params.append(item_id)
        q = f"UPDATE items SET {', '.join(fields)} WHERE item_id=?"
        self.db.execute(q, params, commit=True)

    def delete(self, item_id):
        # CORREGIDO: cambiar "id" por "item_id"
        self.db.execute("UPDATE items SET activo=0 WHERE item_id=?", [item_id], commit=True)
