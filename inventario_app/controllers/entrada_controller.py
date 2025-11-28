# inventario_app/controllers/entrada_controller.py
from PySide6.QtWidgets import QWidget, QMessageBox, QPushButton, QComboBox, QLineEdit, QTextEdit, QTableWidget, QTableWidgetItem, QLabel, QSpinBox
from utils.helpers import load_ui
from models.items_model import ItemsModel
from models.comprobantes_model import ComprobantesModel
from models.database import db
from datetime import datetime
# AÑADIR ESTA IMPORTACIÓN
from utils.smart_combo_helper import SmartComboHelper

class EntradaController:
    def __init__(self):
        self.view: QWidget | None = None
        self.items_model = ItemsModel()
        self.comp_model = ComprobantesModel()
        self.lines: list[dict] = []  # lista temporal de líneas del comprobante
        self._items_columns = None
        # AÑADIR HELPER DE COMBO INTELIGENTE
        self.smart_combo = None

    def _load_items_columns(self):
        if self._items_columns is None:
            try:
                info = db.query_all("PRAGMA table_info(items)")
                self._items_columns = {row[1]: row[0] for row in info}
            except Exception:
                self._items_columns = {}
        return self._items_columns

    def attach_view(self, parent_widget):
        self.view = load_ui("ui/entrada.ui")
        layout = parent_widget.layout()
        if layout is None:
            raise Exception("El contenedor parent_widget no tiene layout.")
        layout.addWidget(self.view)

        # Widgets esperados
        self.cbo_item = self.view.findChild(QComboBox, "cboInsumo")
        self.txt_cantidad = self.view.findChild(QLineEdit, "txtCantidad")
        self.txt_observaciones = self.view.findChild(QTextEdit, "txtObservaciones")
        self.btn_guardar = self.view.findChild(QPushButton, "btnGuardar")
        self.btn_cancelar = self.view.findChild(QPushButton, "btnCancelar")

        # Opcionales para crear item nuevo
        self.txt_nuevo_descripcion = self.view.findChild(QLineEdit, "txtNuevoDescripcion")
        self.cbo_tipo_item = self.view.findChild(QComboBox, "cboTipoItem")
        self.txt_nuevo_stock = self.view.findChild(QLineEdit, "txtNuevoStock")
        self.tbl = self.view.findChild(QTableWidget, "tablaEntradas")
        self.btn_agregar = self.view.findChild(QPushButton, "btnAgregarLinea")

        # CONFIGURAR COMBO INTELIGENTE
        if self.cbo_item:
            self.smart_combo = SmartComboHelper(self.cbo_item, self.items_model)

        # Conexiones
        if self.btn_guardar:
            self.btn_guardar.clicked.connect(self.guardar_comprobante)
        if self.btn_cancelar:
            self.btn_cancelar.clicked.connect(self.cancelar)
        if self.btn_agregar:
            self.btn_agregar.clicked.connect(self.agregar_linea)

        # Cargar items a combo (ahora lo hace SmartComboHelper automáticamente)
        # self.cargar_items()  # YA NO ES NECESARIO

        # Inicializar tabla si existe
        if self.tbl:
            self.tbl.setColumnCount(4)
            self.tbl.setHorizontalHeaderLabels(["Descripción", "Cantidad", "Consumible", "Observaciones"])

    def on_show(self):
        # Refrescar items cuando se muestre
        if self.smart_combo:
            self.smart_combo.refresh_items()

    # ELIMINAR método cargar_items() - AHORA LO HACE SMARTCOMBOHELPER
    # def cargar_items(self): ... 

    def agregar_linea(self):
        """Agrega una línea temporal desde los campos del formulario"""
        # Obtener item_id usando el smart combo
        item_id = None
        descripcion = ""
        es_consumible = 0

        if self.smart_combo:
            item_id = self.smart_combo.get_selected_item_id()
            if item_id:
                row = self.items_model.get_by_id(item_id)
                if row:
                    try:
                        descripcion = row[3]
                        es_consumible = int(row[5])
                    except Exception:
                        descripcion = str(row)
                        es_consumible = 0

        # Resto del método permanece igual...
        crear_nuevo = False
        if self.txt_nuevo_descripcion and self.txt_nuevo_descripcion.text().strip():
            crear_nuevo = True
            descripcion = self.txt_nuevo_descripcion.text().strip()
            tipo = self.cbo_tipo_item.currentText() if self.cbo_tipo_item else "INSUMO"
            try:
                stock_inicial = int(self.txt_nuevo_stock.text()) if self.txt_nuevo_stock and self.txt_nuevo_stock.text().strip() else 0
            except Exception:
                stock_inicial = 0

        try:
            cantidad = int(self.txt_cantidad.text().strip()) if self.txt_cantidad and self.txt_cantidad.text().strip() else 0
            if cantidad <= 0:
                raise ValueError
        except Exception:
            QMessageBox.warning(self.view, "Error", "Cantidad inválida. Ingrese un número entero mayor que 0.")
            return

        observ = self.txt_observaciones.toPlainText().strip() if self.txt_observaciones else ""

        line = {
            "item_id": item_id,
            "descripcion": descripcion,
            "cantidad": cantidad,
            "unidad": None,
            "costo_unitario": None,
            "es_consumible": es_consumible,
            "observaciones": observ
        }

        if crear_nuevo:
            line["crear_item_nuevo"] = True
            line["datos_item_nuevo"] = {
                "nombre": descripcion,
                "tipo": tipo,
                "categoria": None,
                "es_consumible": 1 if (self.cbo_tipo_item and self.cbo_tipo_item.currentText().upper().strip()=="INSUMO" and True) else 0,
                "ubicacion": None,
                "stock_min": 0,
                "marca": None,
                "modelo": None,
                "referencia": None,
                "observaciones": None,
                "codigo": None
            }

        self.lines.append(line)
        self._refresh_table()

        # Clear form
        if self.txt_cantidad:
            self.txt_cantidad.clear()
        if self.txt_observaciones:
            self.txt_observaciones.clear()
        if self.txt_nuevo_descripcion:
            self.txt_nuevo_descripcion.clear()
        
        QMessageBox.information(self.view, "Línea añadida", "La línea fue añadida a la lista temporal.")

    def _refresh_table(self):
        if not self.tbl:
            return
        self.tbl.setRowCount(len(self.lines))
        for i, ln in enumerate(self.lines):
            desc = ln.get("descripcion", "")
            cant = str(ln.get("cantidad", ""))
            consum = "Sí" if ln.get("es_consumible") else "No"
            obs = ln.get("observaciones", "")
            self.tbl.setItem(i, 0, QTableWidgetItem(desc))
            self.tbl.setItem(i, 1, QTableWidgetItem(cant))
            self.tbl.setItem(i, 2, QTableWidgetItem(consum))
            self.tbl.setItem(i, 3, QTableWidgetItem(obs))

    def guardar_comprobante(self):
        # si no hay líneas y no hay intento de guardar una única línea, abortar
        if not self.lines:
            # intentar guardar una única línea directamente (compatibilidad con UI muy simple)
            try:
                cantidad = int(self.txt_cantidad.text().strip())
            except Exception:
                QMessageBox.warning(self.view, "Error", "No hay líneas para guardar.")
                return
            # construir línea única
            selected_id = self.cbo_item.currentData() if self.cbo_item and self.cbo_item.currentIndex() >= 0 else None
            descripcion = ""
            es_consumible = 0
            if selected_id:
                row = self.items_model.get_by_id(selected_id)
                try:
                    descripcion = row[3]
                    es_consumible = int(row[5])
                except Exception:
                    descripcion = str(row)
            else:
                if self.txt_nuevo_descripcion:
                    descripcion = self.txt_nuevo_descripcion.text().strip()
            self.lines.append({
                "item_id": selected_id,
                "descripcion": descripcion,
                "cantidad": cantidad,
                "es_consumible": es_consumible,
                "crear_item_nuevo": False
            })

        # Prepara payload para modelo
        lista = []
        for ln in self.lines:
            entry = {
                "item_id": ln.get("item_id"),
                "descripcion": ln.get("descripcion"),
                "cantidad": ln.get("cantidad"),
                "unidad": ln.get("unidad"),
                "costo_unitario": ln.get("costo_unitario"),
                "es_consumible": ln.get("es_consumible"),
                "observaciones": ln.get("observaciones")
            }
            if ln.get("crear_item_nuevo"):
                entry["crear_item_nuevo"] = True
                entry["datos_item_nuevo"] = ln.get("datos_item_nuevo")
            lista.append(entry)

        try:
            numero = self.comp_model.crear_comprobante("ENTRADA", None, None, None, None, lista)
            QMessageBox.information(self.view, "OK", f"Comprobante creado: {numero}")
            # limpiar
            self.lines = []
            self._refresh_table()
            # refrescar items en combo
            self.cargar_items()
        except Exception as ex:
            QMessageBox.critical(self.view, "Error", f"No se pudo crear comprobante:\n{ex}")

    def cancelar(self):
        self.lines = []
        self._refresh_table()
        if self.txt_cantidad:
            self.txt_cantidad.clear()
        if self.txt_observaciones:
            self.txt_observaciones.clear()
        if self.txt_nuevo_descripcion:
            self.txt_nuevo_descripcion.clear()
        QMessageBox.information(self.view, "Cancelado", "Formulario limpiado.")
