# inventario_app/utils/helpers.py
from PySide6.QtUiTools import QUiLoader
from PySide6.QtCore import QFile
from PySide6.QtWidgets import QWidget

def load_ui(path: str) -> QWidget:
    """
    Carga un .ui y devuelve el widget raíz.
    path: ruta relativa o absoluta al .ui
    """
    loader = QUiLoader()
    ui_file = QFile(path)
    if not ui_file.open(QFile.ReadOnly):
        raise FileNotFoundError(f"UI file not found: {path}")
    widget = loader.load(ui_file)
    ui_file.close()
    return widget
