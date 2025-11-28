import sqlite3
import os


class Database:
    """
    Clase principal para gestionar la conexión SQLite,
    aplicar el schema inicial y ejecutar consultas seguras.
    """

    def __init__(self):
        # Ruta ABSOLUTA a la carpeta models
        BASE_DIR = os.path.dirname(os.path.abspath(__file__))

        # Rutas absolutas de DB y schema
        self.db_path = os.path.join(BASE_DIR, "..", "database", "inventario.db")
        self.schema_path = os.path.join(BASE_DIR, "..", "database", "schema.sql")

        # Normalizar rutas
        self.db_path = os.path.abspath(self.db_path)
        self.schema_path = os.path.abspath(self.schema_path)

        # Crear carpeta database si no existe
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)

        # Inicializar DB
        self._initialize_database()

    # -------------------------------------------------------
    # INICIALIZACIÓN DE LA BASE DE DATOS
    # -------------------------------------------------------
    def _initialize_database(self):
        db_exists = os.path.exists(self.db_path)

        conn = sqlite3.connect(self.db_path)
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.commit()

        if not db_exists:
            print("🔧 Creando base de datos y aplicando schema.sql…")
            self._apply_schema(conn)

        conn.close()

    def _apply_schema(self, conn):
        if not os.path.exists(self.schema_path):
            raise FileNotFoundError(f"schema.sql no encontrado en: {self.schema_path}")

        with open(self.schema_path, "r", encoding="utf-8") as f:
            sql_script = f.read()

        conn.executescript(sql_script)
        conn.commit()

    # -------------------------------------------------------
    # MÉTODOS DE CONSULTA
    # -------------------------------------------------------
    def execute(self, query, params=None, commit=False):
        params = params or []
        conn = sqlite3.connect(self.db_path)
        conn.execute("PRAGMA foreign_keys = ON;")
        cursor = conn.cursor()

        cursor.execute(query, params)

        if commit:
            conn.commit()

        conn.close()

    def query_one(self, query, params=None):
        params = params or []
        conn = sqlite3.connect(self.db_path)
        conn.execute("PRAGMA foreign_keys = ON;")
        cursor = conn.cursor()

        cursor.execute(query, params)
        result = cursor.fetchone()

        conn.close()
        return result

    def query_all(self, query, params=None):
        params = params or []
        conn = sqlite3.connect(self.db_path)
        conn.execute("PRAGMA foreign_keys = ON;")
        cursor = conn.cursor()

        cursor.execute(query, params)
        results = cursor.fetchall()

        conn.close()
        return results

    def execute_return_id(self, query, params=None):
        params = params or []
        conn = sqlite3.connect(self.db_path)
        conn.execute("PRAGMA foreign_keys = ON;")
        cursor = conn.cursor()

        cursor.execute(query, params)
        new_id = cursor.lastrowid
        conn.commit()
        conn.close()

        return new_id


# Instancia global
db = Database()
