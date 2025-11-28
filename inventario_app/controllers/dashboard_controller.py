# inventario_app/controllers/dashboard_controller.py
from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout, QTableWidgetItem
from utils.helpers import load_ui
from models.movimientos_model import MovimientosModel
from models.items_model import ItemsModel
from PySide6.QtWidgets import QWidget as QW
from matplotlib.figure import Figure
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas

class DashboardController:
    def __init__(self):
        self.view = None
        self.mov_model = MovimientosModel()
        self.items_model = ItemsModel()
        self.canvas_categoria = None
        self.canvas_tipo = None

    def attach_view(self, parent_widget: QWidget):
        self.view = load_ui("ui/dashboard.ui")
        layout = parent_widget.layout()
        if layout is None:
            raise Exception("El contenedor parent_widget no tiene layout.")
        layout.addWidget(self.view)

        # localizar widgets clave
        self.lblTitulo = self.view.findChild(QLabel, "lblTitulo")
        self.lblUsuario = self.view.findChild(QLabel, "lblUsuario")
        self.lblFechaActual = self.view.findChild(QLabel, "lblFechaActual")

        # KPI widgets
        self.val_items = self.view.findChild(QLabel, "valueItemsTotales")
        self.val_stock = self.view.findChild(QLabel, "valueStockTotal")
        self.val_mov = self.view.findChild(QLabel, "valueMovMes")
        self.val_dev = self.view.findChild(QLabel, "valuePendientesDev")

        # Table
        self.tbl = self.view.findChild(object, "tblUltimosMovimientos")
        if self.tbl:
            self.tbl.setColumnCount(6)
            self.tbl.setHorizontalHeaderLabels(['Tipo','Número','Fecha','Proyecto','Trabajador', 'Items'])
            self.tbl.setAlternatingRowColors(True)

        # Chart containers
        self.chart_cat_w = self.view.findChild(QW, "chartCategorias")
        self.chart_tip_w = self.view.findChild(QW, "chartTipos")

    def on_show(self):
        # actualizar KPIs
        items = self.items_model.get_all()
        total_items = len(items)
        total_stock = sum([r[8] if len(r) > 8 and isinstance(r[8], int) else 0 for r in items])  # stock index 8
        if self.val_items: self.val_items.setText(str(total_items))
        if self.val_stock: self.val_stock.setText(str(total_stock))
        if self.val_mov: self.val_mov.setText(str(len(self.mov_model.get_recent(limit=30))))
        if self.val_dev: self.val_dev.setText(str(self.mov_model.count_pending_devoluciones()))

        # llenar tabla con últimos movimientos
        rows = self.mov_model.get_last(10) if hasattr(self.mov_model, "get_last") else []
        if self.tbl:
            self.tbl.setRowCount(len(rows))
            for i, r in enumerate(rows):
                tipo = r[0] if len(r) > 0 else ""
                numero = str(r[1]) if len(r) > 1 else ""
                fecha = str(r[2]) if len(r) > 2 else ""
                proyecto = str(r[3]) if len(r) > 3 else ""
                trabajador = str(r[4]) if len(r) > 4 else ""
                items_description = str(r[5]) if len(r) > 5 else ""
                self.tbl.setItem(i, 0, QTableWidgetItem(tipo))
                self.tbl.setItem(i, 1, QTableWidgetItem(numero))
                self.tbl.setItem(i, 2, QTableWidgetItem(fecha))
                self.tbl.setItem(i, 3, QTableWidgetItem(proyecto))
                self.tbl.setItem(i, 4, QTableWidgetItem(trabajador))
                self.tbl.setItem(i, 5, QTableWidgetItem(items_description))

        # graficos
        self._draw_categoria_chart(items)
        self._draw_tipo_chart(items)

    def _draw_categoria_chart(self, items):
        # agrupar por categoria
        cats = {}
        for r in items:
            cat = r[4] if len(r) > 4 else "Sin categoría"
            stock = r[8] if len(r) > 8 and isinstance(r[8], int) else 0
            cats[cat] = cats.get(cat, 0) + stock
        names = list(cats.keys())[:8]
        values = [cats[n] for n in names]

        fig = Figure(figsize=(6,2.5), tight_layout=True)
        ax = fig.add_subplot(111)
        ax.bar(names, values)
        ax.set_title("Stock por categoría")
        ax.tick_params(axis='x', rotation=30)

        canvas = FigureCanvas(fig)
        # limpiar container y añadir
        if self.chart_cat_w:
            lay = self.chart_cat_w.layout()
            if lay is None:
                lay = QVBoxLayout(self.chart_cat_w)
                self.chart_cat_w.setLayout(lay)
            # eliminar hijos
            while lay.count() > 0:
                w = lay.takeAt(0).widget()
                if w:
                    w.deleteLater()
            lay.addWidget(canvas)

    def _draw_tipo_chart(self, items):
        # consumibles vs herramientas
        cons = sum(1 for r in items if len(r) > 5 and int(r[5])==1)
        herr = sum(1 for r in items if len(r) > 2 and str(r[2]).upper().startswith("H"))
        labels = ["Consumibles", "Herramientas"]
        vals = [cons, herr]

        if sum(vals) == 0:
            # No hay datos para dibujar el gráfico, limpiar el contenedor si es necesario
            if self.chart_tip_w:
                lay = self.chart_tip_w.layout()
                if lay:
                    while lay.count() > 0:
                        w = lay.takeAt(0).widget()
                        if w:
                            w.deleteLater()
            return

        fig = Figure(figsize=(4,2.5), tight_layout=True)
        ax = fig.add_subplot(111)
        ax.pie(vals, labels=labels, autopct="%1.0f%%")
        ax.set_title("Consumibles vs Herramientas")

        canvas = FigureCanvas(fig)
        if self.chart_tip_w:
            lay = self.chart_tip_w.layout()
            if lay is None:
                lay = QVBoxLayout(self.chart_tip_w)
                self.chart_tip_w.setLayout(lay)
            while lay.count() > 0:
                w = lay.takeAt(0).widget()
                if w:
                    w.deleteLater()
            lay.addWidget(canvas)
