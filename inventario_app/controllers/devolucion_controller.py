# inventario_app/controllers/devolucion_controller.py
from PySide6.QtWidgets import QWidget, QMessageBox, QPushButton, QComboBox, QLineEdit, QTextEdit, QTableWidget, QTableWidgetItem, QLabel
from utils.helpers import load_ui
from models.comprobantes_model import ComprobantesModel
from models.items_model import ItemsModel
from models.database import db

class DevolucionController:
    def __init__(self):
        self.view = None
        self.comp_model = ComprobantesModel()
        self.items_model = ItemsModel()
        # Preview data for selected SAL
        self.salida_detalle = None
        self.lista_a_devolver = []  # lista de dicts {item_id, cantidad, observaciones, es_consumible}

    def attach_view(self, parent_widget):
        self.view = load_ui("ui/devolucion.ui")
        layout = parent_widget.layout()
        if layout is None:
            raise Exception("El contenedor parent_widget no tiene layout.")
        layout.addWidget(self.view)

        # Widgets
        self.cbo_numero = self.view.findChild(QComboBox, "cboNumeroComprobante") or self.view.findChild(QComboBox, "cboComprobante")
        self.tbl_preview = self.view.findChild(QTableWidget, "tablaDevolucionPreview") or self.view.findChild(QTableWidget, "tablaDetalleSalida")
        self.txt_cantidad = self.view.findChild(QLineEdit, "txtCantidad")
        self.txt_observaciones = self.view.findChild(QTextEdit, "txtObservaciones")
        self.btn_buscar = self.view.findChild(QPushButton, "btnBuscarComprobante")
        self.btn_guardar = self.view.findChild(QPushButton, "btnGuardar")
        self.btn_cancelar = self.view.findChild(QPushButton, "btnCancelar")
        self.btn_agregar = self.view.findChild(QPushButton, "btnAgregarLinea")

        # Conexiones
        if self.btn_buscar:
            self.btn_buscar.clicked.connect(self.cargar_comprobantes_sal)
        if self.cbo_numero:
            try:
                self.cbo_numero.currentIndexChanged.connect(self._on_numero_changed)
            except Exception:
                pass
        if self.btn_agregar:
            self.btn_agregar.clicked.connect(self.agregar_linea_seleccionada)
        if self.btn_guardar:
            self.btn_guardar.clicked.connect(self.guardar_devolucion)
        if self.btn_cancelar:
            self.btn_cancelar.clicked.connect(self.cancelar)

        # inicializar select de salidas
        self._llenar_combo_salidas()

        if self.tbl_preview:
            self.tbl_preview.setColumnCount(6)
            self.tbl_preview.setHorizontalHeaderLabels(["#", "Descripción", "Entregado", "Devuelto", "Pendiente", "A devolver"])

    def on_show(self):
        # refrescar combo
        self._llenar_combo_salidas()

    def _llenar_combo_salidas(self):
        if not self.cbo_numero:
            return
        self.cbo_numero.clear()
        salidas = self.comp_model.listar_comprobantes(tipo="SALIDA")
        for s in salidas:
            # s: row from comprobantes table; index 0=id, index 2=numero
            cid = s[0]
            numero = s[2] if len(s) > 2 else str(s)
            display = f"{numero}"
            self.cbo_numero.addItem(display, numero)

    def _on_numero_changed(self, idx):
        numero = self.cbo_numero.currentData()
        if numero:
            self.cargar_preview_de_salida(numero)

    def cargar_comprobantes_sal(self):
        # refill combo (manual)
        self._llenar_combo_salidas()
        QMessageBox.information(self.view, "Comprobantes", "Lista de comprobantes de salida actualizada.")

    def cargar_preview_de_salida(self, numero):
        """Carga detalle de la SAL seleccionada y calcula devuelto/pendiente"""
        detalle = self.comp_model.get_comprobante_by_numero(numero)
        if not detalle:
            QMessageBox.warning(self.view, "Error", "No se encontró el comprobante seleccionado.")
            return
        cab = detalle["cabecera"]
        items = detalle["items"]  # lista de tuplas de comprobante_items
        # Para cada item necesitamos sumar lo ya devuelto en el comprobante DEV asociado (si existe)
        # Buscar comprobante DEV vinculado
        conn = db
        # Obtener id de la cabecera seleccionada
        sal_id = cab[0]
        # buscar comprobante DEV con ref_comprobante_id = sal_id
        devs = self.comp_model.listar_comprobantes(tipo="DEVOLUCION", numero=None, proyecto_id=None, trabajador_id=None)
        # We'll compute per-line devuelto sum by querying comprobante_items where comprobante_id in DEV with ref_comprobante_id = sal_id
        # First, get DEV id if exists
        conn_db = db
        query = "SELECT id FROM comprobantes WHERE tipo='DEVOLUCION' AND ref_comprobante_id=?"
        res = conn_db.query_all(query, [sal_id])
        dev_id = res[0][0] if res else None

        # Build items summary: for each linea original compute sum de devoluciones
        preview = []
        for idx, it in enumerate(items, start=1):
            # it structure: (id, comprobante_id, item_id, descripcion, cantidad, cantidad_devuelta, unidad, costo_unitario, observaciones, es_consumible, fecha_devolucion, linea_origen_id)
            # but because select * order may vary, we'll try to map by probable positions
            item_line_id = it[0]
            # find item_id and descripcion and cantidad
            # attempt common ordering:
            try:
                comprobante_id = it[1]
                item_id = it[2]
                descripcion = it[3]
                cantidad_entregada = int(it[4])
                cantidad_devuelta_acum = int(it[5]) if len(it) > 5 else 0
            except Exception:
                # fallback generic
                item_id = it[2] if len(it) > 2 else None
                descripcion = str(item_id)
                cantidad_entregada = int(it[4]) if len(it) > 4 else 0
                cantidad_devuelta_acum = 0

            # compute sum of devoluciones: if dev_id exists, sum lines for same item_id
            dev_sum = 0
            if dev_id:
                rows = conn_db.query_all("SELECT cantidad FROM comprobante_items WHERE comprobante_id=? AND item_id=?", [dev_id, item_id])
                for r in rows:
                    try:
                        dev_sum += int(r[0])
                    except Exception:
                        pass

            pendiente = cantidad_entregada - dev_sum
            preview.append({
                "line_id": item_line_id,
                "item_id": item_id,
                "descripcion": descripcion,
                "entregado": cantidad_entregada,
                "devuelto": dev_sum,
                "pendiente": pendiente,
                "es_consumible": int(it[9]) if len(it) > 9 else 0
            })

        # Guardar preview y reset lista a devolver
        self.salida_detalle = {
            "numero": numero,
            "cabecera": cab,
            "items": preview
        }
        self.lista_a_devolver = []
        # Mostrar en tabla
        self._refresh_preview_table()

    def _refresh_preview_table(self):
        if not self.tbl_preview or not self.salida_detalle:
            return
        items = self.salida_detalle["items"]
        self.tbl_preview.setRowCount(len(items))
        for i, it in enumerate(items):
            self.tbl_preview.setItem(i, 0, QTableWidgetItem(str(i+1)))
            self.tbl_preview.setItem(i, 1, QTableWidgetItem(it["descripcion"]))
            self.tbl_preview.setItem(i, 2, QTableWidgetItem(str(it["entregado"])))
            self.tbl_preview.setItem(i, 3, QTableWidgetItem(str(it["devuelto"])))
            self.tbl_preview.setItem(i, 4, QTableWidgetItem(str(it["pendiente"])))
            # columna editable: cantidad a devolver -> por simplicidad usamos txt_cantidad para agregar a lista
            self.tbl_preview.setItem(i, 5, QTableWidgetItem(""))  # vacio para que usuario pueda indicar cantidad en UI si lo permite

    def agregar_linea_seleccionada(self):
        """Agregar a lista_a_devolver la cantidad indicada en la fila seleccionada o en txt_cantidad"""
        if not self.salida_detalle:
            QMessageBox.warning(self.view, "Error", "No hay una salida cargada.")
            return
        current_row = -1
        if self.tbl_preview:
            current_row = self.tbl_preview.currentRow()
        if current_row < 0:
            QMessageBox.warning(self.view, "Error", "Seleccione una fila en la vista previa o ingrese item y cantidad manualmente.")
            return
        try:
            acudir = self.tbl_preview.item(current_row, 5)
            cantidad_text = acudir.text().strip() if acudir else ""
            if not cantidad_text:
                # fallback to txt_cantidad
                cantidad_text = self.txt_cantidad.text().strip() if self.txt_cantidad else ""
            cantidad = int(cantidad_text)
        except Exception:
            QMessageBox.warning(self.view, "Error", "Cantidad inválida para devolver.")
            return

        item = self.salida_detalle["items"][current_row]
        pendiente = item["pendiente"]
        if cantidad <= 0 or cantidad > pendiente:
            QMessageBox.warning(self.view, "Error", f"Cantidad inválida. Pendiente disponible: {pendiente}")
            return

        observ = self.txt_observaciones.toPlainText().strip() if self.txt_observaciones else ""
        self.lista_a_devolver.append({
            "item_id": item["item_id"],
            "cantidad": cantidad,
            "observaciones": observ,
            "es_consumible": item.get("es_consumible", 0)
        })
        QMessageBox.information(self.view, "Línea añadida", "La línea de devolución fue añadida.")
        # opcional: limpiar campo de cantidad en tabla o txt
        if self.txt_cantidad:
            self.txt_cantidad.clear()
        # actualizar pendiente localmente para evitar duplicados
        item["pendiente"] -= cantidad
        self._refresh_preview_table()

    def guardar_devolucion(self):
        # valida que haya lista a devolver
        if not self.lista_a_devolver:
            QMessageBox.warning(self.view, "Error", "No hay líneas para devolver.")
            return
        numero_salida = self.salida_detalle["numero"]
        try:
            numero_dev = self.comp_model.agregar_devolucion_a_salida(numero_salida, self.lista_a_devolver, usuario=None)
            QMessageBox.information(self.view, "OK", f"Devolución registrada en: {numero_dev}")
            # limpiar
            self.salida_detalle = None
            self.lista_a_devolver = []
            # refrescar combo y tabla
            self._llenar_combo_salidas()
            if self.tbl_preview:
                self.tbl_preview.setRowCount(0)
        except Exception as ex:
            QMessageBox.critical(self.view, "Error", f"No se pudo registrar la devolución:\n{ex}")

    def cancelar(self):
        self.salida_detalle = None
        self.lista_a_devolver = []
        if self.tbl_preview:
            self.tbl_preview.setRowCount(0)
        if self.txt_cantidad:
            self.txt_cantidad.clear()
        if self.txt_observaciones:
            self.txt_observaciones.clear()
        QMessageBox.information(self.view, "Cancelado", "Operación cancelada y formulario limpiado.")
