from typing import Optional
from PySide6.QtWidgets import QWidget
from models.insumos_model import InsumosModel
from models.movimientos_model import MovimientosModel


class DevolucionController:
    def __init__(self, main_window):
        self.main_window = main_window
        self.view: Optional[QWidget] = None

    def attach_view(self, widget: QWidget):
        self.view = widget

    def on_show(self):
        _ = InsumosModel.get_all()

    def crear_devolucion(self, insumo_id: int, cantidad: int, observacion: str = "") -> int:
        return MovimientosModel.create("devolucion", insumo_id, cantidad, observacion=observacion)