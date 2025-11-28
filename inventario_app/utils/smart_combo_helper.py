# inventario_app/utils/smart_combo_helper.py
from PySide6.QtWidgets import QComboBox, QCompleter
from PySide6.QtCore import Qt, QStringListModel

class SmartComboHelper:
    def __init__(self, combo_box, items_model):
        self.combo = combo_box
        self.items_model = items_model
        self.all_items = []
        self.setup_smart_combo()
    
    def setup_smart_combo(self):
        """Configura el combo con búsqueda inteligente"""
        self.combo.setEditable(True)
        self.combo.setInsertPolicy(QComboBox.NoInsert)
        
        # Configurar completer
        completer = QCompleter()
        completer.setCaseSensitivity(Qt.CaseInsensitive)
        completer.setFilterMode(Qt.MatchContains)
        completer.setCompletionMode(QCompleter.PopupCompletion)
        self.combo.setCompleter(completer)
        
        # Cargar datos iniciales
        self.load_all_items()
        
        # Conectar señales para búsqueda en tiempo real
        self.combo.editTextChanged.connect(self.on_text_changed)
    
    def load_all_items(self):
        """Carga todos los items y configura el combo"""
        self.all_items = self.items_model.get_all()
        self.combo.clear()
        
        for item in self.all_items:
            # item es una tupla: (id, codigo, tipo, descripcion, categoria, es_consumible, estado, ubicacion, stock, ...)
            item_id = item[0]
            descripcion = item[3] if len(item) > 3 else "Sin descripción"
            codigo = item[1] if item[1] else f"ID:{item_id}"
            
            # Formato: "ID - Descripción (Código)"
            display_text = f"{item_id} - {descripcion} ({codigo})"
            self.combo.addItem(display_text, item_id)
        
        # Configurar modelo para el completer
        display_texts = [self.combo.itemText(i) for i in range(self.combo.count())]
        completer_model = QStringListModel(display_texts)
        self.combo.completer().setModel(completer_model)
    
    def on_text_changed(self, text):
        """Búsqueda en tiempo real - bidireccional"""
        if not text or len(text) < 2:
            return
        
        # Si es un número, buscar por ID
        if text.strip().isdigit():
            item_id = int(text.strip())
            self._select_by_id(item_id)
        
        # Si contiene letras, buscar por descripción o código
        else:
            self._search_by_text(text)
    
    def _select_by_id(self, item_id):
        """Selecciona automáticamente cuando se escribe un ID"""
        for i in range(self.combo.count()):
            if self.combo.itemData(i) == item_id:
                self.combo.setCurrentIndex(i)
                return
        
        # Si no encuentra, buscar en la base de datos
        item = self.items_model.get_by_id(item_id)
        if item:
            descripcion = item[3] if len(item) > 3 else "Sin descripción"
            codigo = item[1] if item[1] else f"ID:{item_id}"
            display_text = f"{item_id} - {descripcion} ({codigo})"
            self.combo.setEditText(display_text)
    
    def _search_by_text(self, text):
        """Filtra items por texto en descripción o código"""
        text_lower = text.lower()
        filtered_items = []
        
        for item in self.all_items:
            item_id = item[0]
            descripcion = item[3] if len(item) > 3 else ""
            codigo = item[1] if item[1] else ""
            
            # Buscar en descripción y código
            if (text_lower in descripcion.lower() or 
                text_lower in str(codigo).lower() or
                text_lower in str(item_id)):
                
                display_text = f"{item_id} - {descripcion} ({codigo})"
                filtered_items.append((display_text, item_id))
        
        # Actualizar combo con resultados filtrados
        if filtered_items:
            current_text = self.combo.currentText()
            self.combo.clear()
            for display_text, item_id in filtered_items:
                self.combo.addItem(display_text, item_id)
            
            # Restaurar el texto de búsqueda
            self.combo.setEditText(current_text)
            
            # Actualizar completer
            display_texts = [display for display, _ in filtered_items]
            completer_model = QStringListModel(display_texts)
            self.combo.completer().setModel(completer_model)
    
    def get_selected_item_id(self):
        """Obtiene el ID del item seleccionado"""
        if self.combo.currentIndex() >= 0:
            return self.combo.currentData()
        return None
    
    def refresh_items(self):
        """Actualiza la lista de items"""
        self.load_all_items()