# inventario_app/controllers/main_controller.py
from PySide6.QtWidgets import QWidget, QPushButton
from utils.helpers import load_ui

from controllers.entrada_controller import EntradaController
from controllers.salida_controller import SalidaController
from controllers.devolucion_controller import DevolucionController
from controllers.dashboard_controller import DashboardController

# Importar ThemeManager - asumiendo que está en utils/theme_manager.py
from utils.theme_manager import ThemeManager


class MainController:
    def __init__(self):
        # Cargar UI principal
        self.view = load_ui("ui/main_window.ui")

        # --- THEME MANAGER ---
        self.theme = ThemeManager()
        qss = self.theme.load_qss()
        if qss:
            self.view.setStyleSheet(qss)
        else:
            # Fallback al style.qss original si ThemeManager no carga
            try:
                with open("ui/style.qss", "r") as f:
                    self.view.setStyleSheet(f.read())
            except Exception as e:
                print("No se pudo cargar style.qss:", e)

        # Contenedor donde se insertan las vistas
        self.content: QWidget = self.view.findChild(QWidget, "content")
        if not self.content or not self.content.layout():
            raise Exception("ERROR: el widget 'content' no existe o no tiene layout.")

        # --- CONFIGURAR SWITCH DE TEMA ---
        self._setup_theme_switch()

        # Instanciar controladores
        self.entrada_controller = EntradaController()
        self.salida_controller = SalidaController()
        self.devolucion_controller = DevolucionController()
        self.dashboard_controller = DashboardController()

        # Conectar navegación
        self._connect_nav_buttons()

        # Mostrar dashboard inicial
        self.show_dashboard()

    def _setup_theme_switch(self):
        """Configura el interruptor de tema claro/oscuro"""
        try:
            # Buscar el switch y el label del icono en la UI
            switch = self.view.findChild(QWidget, "switchTheme")  # Ajusta el nombre según tu UI
            lbl_icon = self.view.findChild(QWidget, "lblIconTheme")  # Ajusta el nombre según tu UI
            
            # Configurar estado inicial del switch
            if switch:
                is_dark = self.theme.get_theme() == "dark"
                switch.setChecked(is_dark)
                
                # Actualizar icono inicial
                if lbl_icon:
                    lbl_icon.setText("🌙" if is_dark else "☀️")

                # Conectar el evento de cambio
                def on_toggle(checked):
                    new_theme = "dark" if checked else "light"
                    self.theme.set_theme(new_theme)
                    qss = self.theme.load_qss()
                    if qss:
                        self.view.setStyleSheet(qss)
                    # Actualizar icono
                    if lbl_icon:
                        lbl_icon.setText("🌙" if checked else "☀️")

                switch.toggled.connect(on_toggle)
                
        except Exception as e:
            print("No se pudo conectar switchTheme:", e)

    # ----------------------------------------------
    # Limpieza del área de contenido
    # ----------------------------------------------
    def _clear_content(self):
        layout = self.content.layout()
        while layout.count() > 0:
            item = layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

    # ----------------------------------------------
    # Conectar botones
    # ----------------------------------------------
    def _connect_nav_buttons(self):
        self._connect_button("btnEntradas", self.show_entrada)
        self._connect_button("btnSalidas", self.show_salida)
        self._connect_button("btnDevoluciones", self.show_devolucion)
        self._connect_button("btnDashboard", self.show_dashboard)

    def _connect_button(self, name, func):
        btn = self.view.findChild(QPushButton, name)
        if btn:
            btn.clicked.connect(func)
        else:
            print(f"⚠️ ADVERTENCIA: No se encontró el botón {name} en main_window.ui")

    # ----------------------------------------------
    # Mostrar cada vista
    # ----------------------------------------------
    def show_entrada(self):
        self._clear_content()
        self.entrada_controller.attach_view(self.content)
        self.entrada_controller.on_show()

    def show_salida(self):
        self._clear_content()
        self.salida_controller.attach_view(self.content)
        self.salida_controller.on_show()

    def show_devolucion(self):
        self._clear_content()
        self.devolucion_controller.attach_view(self.content)
        self.devolucion_controller.on_show()

    def show_dashboard(self):
        self._clear_content()
        self.dashboard_controller.attach_view(self.content)
        self.dashboard_controller.on_show()