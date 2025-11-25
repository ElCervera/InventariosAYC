from pathlib import Path
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QPushButton,
    QStackedWidget,
    QLabel,
)

# Garantiza que la base de datos se inicialice al arrancar
from models.database import initialize_database

from controllers.entrada_controller import EntradaController
from controllers.salida_controller import SalidaController
from controllers.devolucion_controller import DevolucionController
from controllers.dashboard_controller import DashboardController


APP_ROOT = Path(__file__).resolve().parent


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Inventario AYC")
        self.resize(1024, 640)

        self._build_ui_fallback()
        self._wire_controllers()

    def _build_ui_fallback(self):
        central = QWidget()
        root_layout = QHBoxLayout(central)
        root_layout.setContentsMargins(8, 8, 8, 8)
        root_layout.setSpacing(8)

        # Panel de navegación
        nav = QVBoxLayout()
        nav.setSpacing(6)
        btn_entradas = QPushButton("Entradas")
        btn_salidas = QPushButton("Salidas")
        btn_devoluciones = QPushButton("Devoluciones")
        btn_dashboard = QPushButton("Dashboard")
        for b in (btn_entradas, btn_salidas, btn_devoluciones, btn_dashboard):
            b.setCursor(Qt.PointingHandCursor)
            nav.addWidget(b)
        nav.addStretch(1)

        # Área principal con páginas
        pages = QStackedWidget()

        page_entradas = QWidget()
        le = QVBoxLayout(page_entradas)
        le.addWidget(QLabel("Vista Entradas (placeholder)"))

        page_salidas = QWidget()
        ls = QVBoxLayout(page_salidas)
        ls.addWidget(QLabel("Vista Salidas (placeholder)"))

        page_devoluciones = QWidget()
        ld = QVBoxLayout(page_devoluciones)
        ld.addWidget(QLabel("Vista Devoluciones (placeholder)"))

        page_dashboard = QWidget()
        ldb = QVBoxLayout(page_dashboard)
        ldb.addWidget(QLabel("Vista Dashboard (placeholder)"))

        pages.addWidget(page_entradas)
        pages.addWidget(page_salidas)
        pages.addWidget(page_devoluciones)
        pages.addWidget(page_dashboard)

        # Conexiones navegación
        btn_entradas.clicked.connect(lambda: self._show_page(0))
        btn_salidas.clicked.connect(lambda: self._show_page(1))
        btn_devoluciones.clicked.connect(lambda: self._show_page(2))
        btn_dashboard.clicked.connect(lambda: self._show_page(3))

        root_layout.addLayout(nav, 0)
        root_layout.addWidget(pages, 1)
        self.setCentralWidget(central)

        # Guarda refs
        self._pages = pages
        self.page_entradas = page_entradas
        self.page_salidas = page_salidas
        self.page_devoluciones = page_devoluciones
        self.page_dashboard = page_dashboard

    def _show_page(self, index: int):
        self._pages.setCurrentIndex(index)
        if index == 0:
            self.entrada_controller.on_show()
        elif index == 1:
            self.salida_controller.on_show()
        elif index == 2:
            self.devolucion_controller.on_show()
        elif index == 3:
            self.dashboard_controller.on_show()

    def _wire_controllers(self):
        self.entrada_controller = EntradaController(self)
        self.salida_controller = SalidaController(self)
        self.devolucion_controller = DevolucionController(self)
        self.dashboard_controller = DashboardController(self)

        self.entrada_controller.attach_view(self.page_entradas)
        self.salida_controller.attach_view(self.page_salidas)
        self.devolucion_controller.attach_view(self.page_devoluciones)
        self.dashboard_controller.attach_view(self.page_dashboard)


def main():
    initialize_database()
    app = QApplication([])
    win = MainWindow()
    win.show()
    app.exec()


if __name__ == "__main__":
    main()