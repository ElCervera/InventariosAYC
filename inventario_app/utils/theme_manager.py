# inventario_app/theme_manager.py
import json
import os

BASE_DIR = os.path.dirname(__file__)
UI_DIR = os.path.join(BASE_DIR, "ui")
CONFIG_FILE = os.path.join(BASE_DIR, "config.json")

class ThemeManager:
    def __init__(self):
        self.current = "dark"  # default
        self._ensure_config()

    def _ensure_config(self):
        if not os.path.exists(CONFIG_FILE):
            self.save_config({"theme": self.current})
        else:
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self.current = data.get("theme", self.current)
            except Exception:
                self.save_config({"theme": self.current})

    def save_config(self, data):
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def set_theme(self, theme_name):
        self.current = theme_name
        self.save_config({"theme": self.current})

    def get_theme(self):
        return self.current

    def load_qss(self):
        # return the qss string for the current theme
        fname = "style_dark.qss" if self.current == "dark" else "style_light.qss"
        path = os.path.join(UI_DIR, fname)
        if not os.path.exists(path):
            return ""
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
