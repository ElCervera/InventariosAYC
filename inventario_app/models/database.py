import sqlite3
import os

class Database:
    """
    Clase principal para gestionar la conexión SQLite,
    aplicar el schema inicial y ejecutar consultas seguras.
    """

    def __init__(self, db_path="inventario_app/database/inventario.db",
                 schema_path="inventario_app/database/schema.sql"):
        self.db_path = db_path
        self.schema_path = schema_path

        # Crea carpetas si no existen
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)

        # Inicializar DB
        self._initialize_database()

    # -------------------------------------------------------
    # INICIALIZACIÓN DE LA BASE DE DATOS
    # -------------------------------------------------------
    def _initialize_database(self):
        """Crea la base de datos y aplica el schema.sql si es necesario."""
        db_exists = os.path.exists(self.db_path)

        conn = sqlite3.connect(self.db_path)
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.commit()

        if not db_exists:
            print("🔧 Creando base de datos y aplicando schema.sql...")
            self._apply_schema(conn)

        conn.close()

    def _apply_schema(self, conn):
        """Aplica las instrucciones de schema.sql."""
        with open(self.schema_path, "r", encoding="utf-8") as f:
            schema_sql = f.read()

        conn.executescript(schema_sql)
        conn.commit()

    # -------------------------------------------------------
    # MÉTODOS DE CONSULTA
    # -------------------------------------------------------
    def execute(self, query, params=None, commit=False):
        """
        Ejecuta una consulta (INSERT, UPDATE, DELETE).
        """
        params = params or []
        conn = sqlite3.connect(self.db_path)
        conn.execute("PRAGMA foreign_keys = ON;")
        cursor = conn.cursor()

        cursor.execute(query, params)

        if commit:
            conn.commit()

        conn.close()

    def query_one(self, query, params=None):
        """
        Devuelve un solo registro.
        """
        params = params or []
        conn = sqlite3.connect(self.db_path)
        conn.execute("PRAGMA foreign_keys = ON;")
        cursor = conn.cursor()

        cursor.execute(query, params)
        result = cursor.fetchone()

        conn.close()
        return result

    def query_all(self, query, params=None):
        """
        Devuelve todos los registros.
        """
        params = params or []
        conn = sqlite3.connect(self.db_path)
        conn.execute("PRAGMA foreign_keys = ON;")
        cursor = conn.cursor()

        cursor.execute(query, params)
        results = cursor.fetchall()

        conn.close()
        return results

    def execute_return_id(self, query, params=None):
        """
        Ejecuta un INSERT y devuelve el ID de la fila creada.
        """
        params = params or []
        conn = sqlite3.connect(self.db_path)
        conn.execute("PRAGMA foreign_keys = ON;")
        cursor = conn.cursor()

        cursor.execute(query, params)
        new_id = cursor.lastrowid
        conn.commit()
        conn.close()

        return new_id


# Instancia global reutilizable en todo el sistema
db = Database()
