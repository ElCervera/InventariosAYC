# inventario_app/models/comprobantes_model.py
import sqlite3
from datetime import datetime
from models.database import db
from models.items_model import ItemsModel

class ComprobantesModel:
    def __init__(self):
        self.db = db
        self.items = ItemsModel()
        self._db_file = db.db_path

    # utilidad: siguiente numero formateado
    def _siguiente_numero(self, tipo_simple: str) -> str:
        """
        tipo_simple: 'ENTRADA' or 'SALIDA'
        retorna 'ENTR-001' o 'SAL-001'
        """
        conn = sqlite3.connect(self._db_file)
        try:
            cur = conn.cursor()
            cur.execute("BEGIN")
            cur.execute("SELECT ultimo_nro FROM numeracion WHERE tipo=?", (tipo_simple,))
            row = cur.fetchone()
            if not row:
                ultimo = 0
                cur.execute("INSERT INTO numeracion(tipo, ultimo_nro) VALUES(?, ?)", (tipo_simple, 0))
            else:
                ultimo = row[0]
            nuevo = ultimo + 1
            cur.execute("UPDATE numeracion SET ultimo_nro=? WHERE tipo=?", (nuevo, tipo_simple))
            conn.commit()
            pref = "ENTR" if tipo_simple == "ENTRADA" else "SAL"
            return f"{pref}-{nuevo:03d}"
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    # crear comprobante ENTRADA o SALIDA (multi-line)
    def crear_comprobante(self, tipo: str, trabajador_id: int | None, proyecto_id: int | None,
                         usuario: str | None, referencia: str | None, lista_items: list[dict]) -> str:
        assert tipo in ("ENTRADA", "SALIDA")
        numero = self._siguiente_numero("ENTRADA" if tipo == "ENTRADA" else "SALIDA")
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        conn = sqlite3.connect(self._db_file)
        try:
            cur = conn.cursor()
            cur.execute("BEGIN")
            # insertar cabecera
            cur.execute("""
                INSERT INTO comprobantes(tipo, numero, fecha, proyecto_id, trabajador_id, usuario, referencia, estado)
                VALUES (?, ?, ?, ?, ?, ?, ?, 'VALIDO')
            """, (tipo, numero, fecha, proyecto_id, trabajador_id, usuario, referencia))
            comprobante_id = cur.lastrowid

            # insertar líneas y actualizar stock según tipo
            for it in lista_items:
                item_id = it.get("item_id")  # puede ser None si se creó nuevo
                descripcion = it.get("descripcion") or ""
                cantidad = int(it.get("cantidad", 0))
                unidad = it.get("unidad")
                costo = it.get("costo_unitario")
                es_consumible = 1 if it.get("es_consumible") else 0
                observ = it.get("observaciones")

                # si item debe crearse nuevo (crear_item_nuevo True)
                if it.get("crear_item_nuevo"):
                    datos = it.get("datos_item_nuevo", {})
                    item_id = self.items.create(
                        descripcion=datos.get("nombre"),
                        tipo=datos.get("tipo", "INSUMO"),
                        categoria=datos.get("categoria"),
                        es_consumible=1 if datos.get("es_consumible") else 0,
                        ubicacion=datos.get("ubicacion"),
                        stock=0,
                        stock_min=datos.get("stock_min", 0),
                        marca=datos.get("marca"),
                        modelo=datos.get("modelo"),
                        referencia=datos.get("referencia"),
                        observaciones=datos.get("observaciones"),
                        codigo=datos.get("codigo")
                    )

                cur.execute("""
                    INSERT INTO comprobante_items
                    (comprobante_id, item_id, descripcion, cantidad, unidad, costo_unitario, observaciones, es_consumible)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (comprobante_id, item_id, descripcion, cantidad, unidad, costo, observ, es_consumible))

                # actualizar stock / historial / movimientos
                if item_id:
                    cur2 = conn.cursor()
                    cur2.execute("SELECT stock FROM items WHERE item_id=?", (item_id,))
                    row = cur2.fetchone()
                    stock_actual = row[0] if row else 0

                    if tipo == "ENTRADA":
                        nuevo_stock = stock_actual + cantidad
                        cur.execute("UPDATE items SET stock=? WHERE item_id=?", (nuevo_stock, item_id))
                        cur.execute("INSERT INTO historial_stock (item_id, stock_anterior, stock_nuevo, fecha, motivo) VALUES (?, ?, ?, ?, 'ENTRADA')", (item_id, stock_actual, nuevo_stock, fecha))
                        cur.execute("INSERT INTO movimientos (tipo, comprobante_id, item_id, proyecto_id, trabajador_id, cantidad, fecha, observaciones) VALUES ('ENTRADA', ?, ?, ?, ?, ?, ?, ?)", (comprobante_id, item_id, proyecto_id, trabajador_id, cantidad, fecha, f"Comprobante {numero}"))
                    else:  # SALIDA
                        nuevo_stock = stock_actual - cantidad
                        if nuevo_stock < 0:
                            raise ValueError(f"Stock insuficiente para item_id={item_id} (actual {stock_actual}, pedido {cantidad})")
                        cur.execute("UPDATE items SET stock=? WHERE item_id=?", (nuevo_stock, item_id))
                        if es_consumible:
                            cur.execute("UPDATE items SET gastados = gastados + ? WHERE item_id=?", (cantidad, item_id))
                        cur.execute("INSERT INTO historial_stock (item_id, stock_anterior, stock_nuevo, fecha, motivo) VALUES (?, ?, ?, ?, 'SALIDA')", (item_id, stock_actual, nuevo_stock, fecha))
                        cur.execute("INSERT INTO movimientos (tipo, comprobante_id, item_id, proyecto_id, trabajador_id, cantidad, fecha, observaciones) VALUES ('SALIDA', ?, ?, ?, ?, ?, ?, ?)", (comprobante_id, item_id, proyecto_id, trabajador_id, cantidad, fecha, f"Comprobante {numero}"))
            conn.commit()
            return numero
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    # agregar devoluciones a una SAL (un único comprobante DEV por SAL)
    def agregar_devolucion_a_salida(self, numero_salida: str, lista_devoluciones: list[dict], usuario: str | None = None) -> str:
        """
        numero_salida: 'SAL-001'
        lista_devoluciones: [{'item_id':..., 'cantidad':..., 'observaciones':..., 'es_consumible':0/1}, ...]
        """
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        conn = sqlite3.connect(self._db_file)
        try:
            cur = conn.cursor()
            cur.execute("BEGIN")
            # encontrar la salida (cabecera)
            cur.execute("SELECT id FROM comprobantes WHERE numero=? AND tipo='SALIDA'", (numero_salida,))
            r = cur.fetchone()
            if not r:
                raise ValueError(f"No existe la salida {numero_salida}")
            salida_id = r[0]

            # buscar o crear comprobante DEV vinculado (ref_comprobante_id)
            numero_dev = f"{numero_salida}-DEV"
            cur.execute("SELECT id FROM comprobantes WHERE numero=? AND tipo='DEVOLUCION' AND ref_comprobante_id=?", (numero_dev, salida_id))
            rdev = cur.fetchone()
            if rdev:
                dev_id = rdev[0]
            else:
                cur.execute("""
                    INSERT INTO comprobantes (tipo, numero, fecha, proyecto_id, trabajador_id, usuario, referencia, estado, ref_comprobante_id)
                    SELECT 'DEVOLUCION', ?, ?, fecha, proyecto_id, trabajador_id, ?, 'VALIDO', ?
                    FROM comprobantes WHERE id=?
                """, (numero_dev, fecha, usuario, salida_id, salida_id))
                dev_id = cur.lastrowid

            # por cada devolución: insertar línea DEV y actualizar stock/historial/ movimientos
            for it in lista_devoluciones:
                item_id = it.get("item_id")
                descripcion = it.get("descripcion", "")
                cantidad = int(it.get("cantidad", 0))
                observ = it.get("observaciones", "")
                es_consumible = 1 if it.get("es_consumible") else 0

                cur.execute("""
                    INSERT INTO comprobante_items
                    (comprobante_id, item_id, descripcion, cantidad, observaciones, es_consumible, fecha_devolucion)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (dev_id, item_id, descripcion, cantidad, observ, es_consumible, fecha))

                if item_id:
                    cur2 = conn.cursor()
                    cur2.execute("SELECT stock FROM items WHERE item_id=?", (item_id,))
                    row = cur2.fetchone()
                    stock_actual = row[0] if row else 0

                    # Para consumibles: la devolución incrementa stock por la cantidad devuelta (se asume que lo devuelto está nuevo)
                    # Las unidades no devueltas siguen como gastadas (esa lógica se maneja al momento de marcar salidas).
                    nuevo_stock = stock_actual + cantidad
                    cur.execute("UPDATE items SET stock=? WHERE item_id=?", (nuevo_stock, item_id))
                    cur.execute("INSERT INTO historial_stock (item_id, stock_anterior, stock_nuevo, fecha, motivo) VALUES (?, ?, ?, ?, 'DEVOLUCION')", (item_id, stock_actual, nuevo_stock, fecha))
                    cur.execute("INSERT INTO movimientos (tipo, comprobante_id, item_id, proyecto_id, trabajador_id, cantidad, fecha, observaciones) VALUES ('DEVOLUCION', ?, ?, NULL, NULL, ?, ?, ?)", (dev_id, item_id, cantidad, fecha, f"Devolución {numero_dev} - {observ}"))
            conn.commit()
            return numero_dev
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    # consultas
    def get_comprobante_by_numero(self, numero: str):
        conn = sqlite3.connect(self._db_file)
        try:
            cur = conn.cursor()
            cur.execute("SELECT * FROM comprobantes WHERE numero=?", (numero,))
            cab = cur.fetchone()
            if not cab:
                return None
            cid = cab[0]
            cur.execute("SELECT * FROM comprobante_items WHERE comprobante_id=?", (cid,))
            items = cur.fetchall()
            return {"cabecera": cab, "items": items}
        finally:
            conn.close()

    def listar_comprobantes(self, tipo=None, numero=None, proyecto_id=None, trabajador_id=None, fecha_desde=None, fecha_hasta=None):
        conn = sqlite3.connect(self._db_file)
        try:
            cur = conn.cursor()
            q = "SELECT * FROM comprobantes WHERE 1=1"
            params = []
            if tipo:
                q += " AND tipo=?"; params.append(tipo)
            if numero:
                q += " AND numero LIKE ?"; params.append(f"%{numero}%")
            if proyecto_id:
                q += " AND proyecto_id=?"; params.append(proyecto_id)
            if trabajador_id:
                q += " AND trabajador_id=?"; params.append(trabajador_id)
            if fecha_desde:
                q += " AND date(fecha) >= date(?)"; params.append(fecha_desde)
            if fecha_hasta:
                q += " AND date(fecha) <= date(?)"; params.append(fecha_hasta)
            q += " ORDER BY fecha DESC"
            cur.execute(q, params)
            return cur.fetchall()
        finally:
            conn.close()
