# inventario_app/controllers/salida_controller.py
from PySide6.QtWidgets import QWidget, QMessageBox, QPushButton, QComboBox, QLineEdit, QTextEdit, QTableWidget, QTableWidgetItem, QLabel
from utils.helpers import load_ui
from models.items_model import ItemsModel
from models.proyectos_model import ProyectosModel
from models.trabajadores_model import TrabajadoresModel
from models.comprobantes_model import ComprobantesModel
from models.database import db

class SalidaController:
    def __init__(self):
        self.view = None
        self.items_model = ItemsModel()
        self.proyectos_model = ProyectosModel()
        self.trabajadores_model = TrabajadoresModel()
        self.comp_model = ComprobantesModel()
        self.lines = []  # líneas temporales de salida

    def attach_view(self, parent_widget):
        self.view = load_ui("ui/salida.ui")
        layout = parent_widget.layout()
        if layout is None:
            raise Exception("El contenedor parent_widget no tiene layout.")
        layout.addWidget(self.view)

        # Widgets esperados
        self.cbo_item = self.view.findChild(QComboBox, "cboInsumo")
        self.cbo_proyecto = self.view.findChild(QComboBox, "cboProyecto")
        self.cbo_trabajador = self.view.findChild(QComboBox, "cboTrabajador")
        self.txt_cantidad = self.view.findChild(QLineEdit, "txtCantidad")
        self.txt_observaciones = self.view.findChild(QTextEdit, "txtObservaciones")
        self.btn_guardar = self.view.findChild(QPushButton, "btnGuardar")
        self.btn_cancelar = self.view.findChild(QPushButton, "btnCancelar")
        self.btn_agregar = self.view.findChild(QPushButton, "btnAgregarLinea")
        self.tbl = self.view.findChild(QTableWidget, "tablaSalidas")
        self.lbl_stock = self.view.findChild(QLabel, "lblStock")  # etiqueta para mostrar stock actual

        # conexiones
        if self.btn_guardar:
            self.btn_guardar.clicked.connect(self.guardar_comprobante)
        if self.btn_cancelar:
            self.btn_cancelar.clicked.connect(self.cancelar)
        if self.btn_agregar:
            self.btn_agregar.clicked.connect(self.agregar_linea)
        if self.cbo_item:
            try:
                self.cbo_item.currentIndexChanged.connect(self._on_item_changed)
            except Exception:
                pass

        # cargar combos
        self.cargar_datos()

        if self.tbl:
            self.tbl.setColumnCount(5)
            self.tbl.setHorizontalHeaderLabels(["Descripción", "Cantidad", "Consumible", "Stock actual", "Observaciones"])

    def on_show(self):
        self.cargar_datos()

    def cargar_datos(self):
        print("=== DEBUG: cargar_datos iniciado ===")
        # items
        if self.cbo_item:
            self.cbo_item.clear()
            items = self.items_model.get_all()
            print(f"DEBUG: Se encontraron {len(items)} items")
            for r in items:
                item_id = r[0]
                descripcion = r[3] if len(r) > 3 else str(r)
                display = f"{descripcion} (ID:{item_id})"
                self.cbo_item.addItem(display, item_id)
            print(f"DEBUG: Combo items cargado con {self.cbo_item.count()} elementos")

        # proyectos
        if self.cbo_proyecto:
            self.cbo_proyecto.clear()
            proyectos = self.proyectos_model.get_all()
            print(f"DEBUG: Se encontraron {len(proyectos)} proyectos")
            for r in proyectos:
                self.cbo_proyecto.addItem(r[1], r[0])
            print(f"DEBUG: Combo proyectos cargado con {self.cbo_proyecto.count()} elementos")

        # trabajadores
        if self.cbo_trabajador:
            self.cbo_trabajador.clear()
            trabajadores = self.trabajadores_model.get_all()
            print(f"DEBUG: Se encontraron {len(trabajadores)} trabajadores")
            for r in trabajadores:
                self.cbo_trabajador.addItem(r[1], r[0])
            print(f"DEBUG: Combo trabajadores cargado con {self.cbo_trabajador.count()} elementos")

    def _on_item_changed(self, idx):
        print(f"=== DEBUG: _on_item_changed - índice: {idx} ===")
        
        if not self.cbo_item or idx < 0:
            if self.lbl_stock:
                self.lbl_stock.setText("Stock: --")
            return
            
        item_id = self.cbo_item.currentData()
        if not item_id:
            return
            
        item_data = self.items_model.get_by_id(item_id)
        if item_data and self.lbl_stock:
            try:
                stock = int(item_data[8])
                # Color según stock
                if stock > 10:
                    color = "#28a745"  # Verde
                elif stock > 0:
                    color = "#ffc107"  # Amarillo
                else:
                    color = "#dc3545"  # Rojo
                    
                self.lbl_stock.setText(f"Stock: <span style='color: {color}; font-weight: bold;'>{stock}</span>")
                self.lbl_stock.setStyleSheet(f"font-weight: bold;")
                
            except (IndexError, ValueError):
                self.lbl_stock.setText("Stock: --")

    def agregar_linea(self):
        print("=== DEBUG: agregar_linea llamado ===")
        
        # 1. Validar que hay un ítem seleccionado
        if not self.cbo_item or self.cbo_item.currentIndex() < 0:
            QMessageBox.warning(self.view, "Error", "Seleccione un ítem de la lista.")
            return False
            
        # 2. Obtener el ID del ítem seleccionado
        item_id = self.cbo_item.currentData()
        if not item_id:
            QMessageBox.warning(self.view, "Error", "No se pudo obtener el ID del ítem seleccionado.")
            return False
            
        print(f"DEBUG: Item ID seleccionado: {item_id}")
        
        # 3. Obtener datos completos del ítem
        item_data = self.items_model.get_by_id(item_id)
        if not item_data:
            QMessageBox.warning(self.view, "Error", "El ítem seleccionado no existe en la base de datos.")
            return False
            
        # 4. Validar y obtener cantidad
        cantidad_text = self.txt_cantidad.text().strip() if self.txt_cantidad else ""
        if not cantidad_text:
            QMessageBox.warning(self.view, "Error", "Ingrese una cantidad.")
            return False
            
        try:
            cantidad = int(cantidad_text)
            if cantidad <= 0:
                raise ValueError("La cantidad debe ser mayor a 0")
        except ValueError:
            QMessageBox.warning(self.view, "Error", "La cantidad debe ser un número entero mayor a 0.")
            return False

        # 5. Validar stock disponible
        try:
            stock_actual = int(item_data[8])  # stock en posición 8
        except (IndexError, ValueError):
            stock_actual = 0
            # Buscar cualquier campo numérico que pueda ser el stock
            for value in item_data:
                if isinstance(value, int) and value > 0:
                    stock_actual = value
                    break

        if cantidad > stock_actual:
            QMessageBox.warning(
                self.view, 
                "Stock insuficiente", 
                f"No hay suficiente stock disponible.\n"
                f"Solicitado: {cantidad}\n"
                f"Disponible: {stock_actual}"
            )
            return False

        # 6. Obtener observaciones
        observaciones = self.txt_observaciones.toPlainText().strip() if self.txt_observaciones else ""

        # 7. Crear la línea con todos los datos
        linea = {
            "item_id": item_id,
            "descripcion": item_data[3] if len(item_data) > 3 else "Sin descripción",
            "cantidad": cantidad,
            "es_consumible": int(item_data[5]) if len(item_data) > 5 else 0,
            "stock_actual": stock_actual,
            "observaciones": observaciones
        }

        # 8. Agregar a la lista y actualizar UI
        self.lines.append(linea)
        self._refresh_table()
        
        # 9. Limpiar campos para próximo ítem (excepto proyecto y trabajador)
        if self.txt_cantidad:
            self.txt_cantidad.clear()
        if self.txt_observaciones:
            self.txt_observaciones.clear()
        
        # 10. Feedback al usuario
        QMessageBox.information(
            self.view, 
            "Ítem agregado", 
            f"✅ {linea['descripcion']}\n"
            f"Cantidad: {cantidad}\n\n"
            f"Líneas en lista: {len(self.lines)}\n"
            f"Puede continuar agregando más ítems."
        )
        
        return True

    def _refresh_table(self):
        print(f"=== DEBUG: _refresh_table - {len(self.lines)} líneas ===")
        if not self.tbl:
            print("DEBUG: Tabla no encontrada")
            return
            
        # Configurar tabla con una columna extra para acciones
        self.tbl.setColumnCount(6)  # +1 para el botón eliminar
        headers = ["Descripción", "Cantidad", "Consumible", "Stock actual", "Observaciones", "Acciones"]
        self.tbl.setHorizontalHeaderLabels(headers)
        
        self.tbl.setRowCount(len(self.lines))
        
        # Actualizar contador de líneas
        lbl_contador = self.view.findChild(QLabel, "lblContadorLineas")
        if lbl_contador:
            lbl_contador.setText(f"Líneas en la lista: {len(self.lines)}")
            # Cambiar color según cantidad
            if len(self.lines) == 0:
                lbl_contador.setStyleSheet("color: #dc3545; font-weight: bold;")
            else:
                lbl_contador.setStyleSheet("color: #28a745; font-weight: bold;")
        
        # Llenar tabla
        for i, linea in enumerate(self.lines):
            # Datos básicos
            self.tbl.setItem(i, 0, QTableWidgetItem(linea.get("descripcion", "")))
            self.tbl.setItem(i, 1, QTableWidgetItem(str(linea.get("cantidad", 0))))
            self.tbl.setItem(i, 2, QTableWidgetItem("Sí" if linea.get("es_consumible") else "No"))
            self.tbl.setItem(i, 3, QTableWidgetItem(str(linea.get("stock_actual", 0))))
            self.tbl.setItem(i, 4, QTableWidgetItem(linea.get("observaciones", "")))
            
            # Botón eliminar
            btn_eliminar = QPushButton("🗑️")
            btn_eliminar.setToolTip("Eliminar esta línea")
            btn_eliminar.setStyleSheet("""
                QPushButton {
                    background-color: #dc3545;
                    color: white;
                    border: none;
                    padding: 5px;
                    border-radius: 3px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #c82333;
                }
            """)
            btn_eliminar.clicked.connect(lambda checked, index=i: self.eliminar_linea(index))
            self.tbl.setCellWidget(i, 5, btn_eliminar)
        
        # Ajustar tamaño de columnas
        self.tbl.resizeColumnsToContents()
        self.tbl.horizontalHeader().setStretchLastSection(False)

    def eliminar_linea(self, index):
        """Elimina una línea específica de la lista"""
        if 0 <= index < len(self.lines):
            linea_eliminada = self.lines[index]
            # Confirmación
            reply = QMessageBox.question(
                self.view,
                "Confirmar eliminación",
                f"¿Está seguro de eliminar este ítem?\n\n"
                f"{linea_eliminada['descripcion']}\n"
                f"Cantidad: {linea_eliminada['cantidad']}",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
            
            if reply == QMessageBox.Yes:
                self.lines.pop(index)
                self._refresh_table()
                QMessageBox.information(self.view, "Línea eliminada", "El ítem fue removido de la lista.")

    def guardar_comprobante(self):
        print("=== DEBUG: guardar_comprobante llamado ===")
        print(f"DEBUG: Líneas a guardar: {len(self.lines)}")
        
        # 1. Validaciones iniciales
        if not self.lines:
            QMessageBox.warning(
                self.view, 
                "Lista vacía", 
                "No hay ítems en la lista.\n\n"
                "Para guardar un comprobante:\n"
                "1. Seleccione un ítem\n"
                "2. Ingrese la cantidad\n" 
                "3. Presione '➕ Agregar Línea'\n"
                "4. Repita para más ítems si es necesario\n"
                "5. Presione '💾 Guardar Comprobante'"
            )
            return

        # 2. Validar proyecto y trabajador
        proyecto_id = self.cbo_proyecto.currentData() if self.cbo_proyecto and self.cbo_proyecto.currentIndex() >= 0 else None
        trabajador_id = self.cbo_trabajador.currentData() if self.cbo_trabajador and self.cbo_trabajador.currentIndex() >= 0 else None
        
        if not proyecto_id:
            QMessageBox.warning(self.view, "Error", "Seleccione un proyecto.")
            return
            
        if not trabajador_id:
            QMessageBox.warning(self.view, "Error", "Seleccione un trabajador.")
            return

        # 3. Confirmación final
        total_items = sum(linea['cantidad'] for linea in self.lines)
        reply = QMessageBox.question(
            self.view,
            "Confirmar salida",
            f"¿Está seguro de crear el comprobante de salida?\n\n"
            f"• Proyecto: {self.cbo_proyecto.currentText()}\n"
            f"• Trabajador: {self.cbo_trabajador.currentText()}\n"
            f"• Total de ítems: {len(self.lines)}\n"
            f"• Total unidades: {total_items}",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.Yes
        )
        
        if reply != QMessageBox.Yes:
            return

        # 4. Preparar datos para el modelo
        lista_items = []
        for linea in self.lines:
            lista_items.append({
                "item_id": linea["item_id"],
                "descripcion": linea["descripcion"],
                "cantidad": linea["cantidad"],
                "unidad": None,
                "costo_unitario": None,
                "es_consumible": linea["es_consumible"],
                "observaciones": linea["observaciones"]
            })

        # 5. Guardar en base de datos
        try:
            numero_comprobante = self.comp_model.crear_comprobante(
                "SALIDA", trabajador_id, proyecto_id, None, None, lista_items
            )
            
            # 6. Éxito - limpiar todo
            success_msg = f"✅ Comprobante creado exitosamente\n\nNúmero: {numero_comprobante}"
            QMessageBox.information(self.view, "Éxito", success_msg)
            
            # Limpiar completamente
            self.lines.clear()
            self._refresh_table()
            if self.txt_cantidad:
                self.txt_cantidad.clear()
            if self.txt_observaciones:
                self.txt_observaciones.clear()
            # Los combos de proyecto y trabajador se mantienen
            
            print("DEBUG: Comprobante guardado exitosamente y formulario limpiado")
            
        except Exception as e:
            error_msg = f"❌ Error al crear comprobante:\n\n{str(e)}"
            QMessageBox.critical(self.view, "Error", error_msg)
            print(f"DEBUG: Error al guardar: {e}")
            


    def cancelar(self):
        print("=== DEBUG: cancelar llamado ===")
        self.lines = []
        self._refresh_table()
        if self.txt_cantidad:
            self.txt_cantidad.clear()
        if self.txt_observaciones:
            self.txt_observaciones.clear()
        QMessageBox.information(self.view, "Cancelado", "Formulario limpiado.")