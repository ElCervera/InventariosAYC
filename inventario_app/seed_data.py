import sqlite3
import os

DB_PATH = os.path.join("database", "inventario.db")

print("🚀 Inyectando datos de prueba...\n")

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

# =============================
# Trabajadores
# =============================
trabajadores = [
    ("Juan Pérez", "12345678", "Ayudante"),
    ("Carlos Ruiz", "98765432", "Operario"),
    ("Luis Sánchez", "45678912", "Oficial"),
    ("Miguel Torres", "55667788", "Maestro"),
    ("Andrea García", "13572468", "Auxiliar"),
]

cur.executemany("""
    INSERT INTO trabajadores (nombre, cedula, cargo)
    VALUES (?, ?, ?)
""", trabajadores)

# =============================
# Proyectos
# =============================
proyectos = [
    ("Edificio Alfa", "Construcción de 12 pisos"),
    ("Puente Norte", "Reparación estructural"),
    ("Vía Central", "Recapeo y ampliación"),
    ("Bodega Sur", "Mantenimiento general"),
    ("Colegio Primavera", "Adecuaciones locativas"),
]

cur.executemany("""
    INSERT INTO proyectos (nombre, descripcion)
    VALUES (?, ?)
""", proyectos)

# =============================
# Items (insumos + herramientas)
# =============================

items = [
    # codigo   tipo          descripcion              categoria    consumo   estado   ubicación   stock  stock_min gastados marca  modelo  referencia obs
    ("HERR-001", "HERRAMIENTA", "Taladro percutor",     "Mecánica", 0,        "BUENO", "Bodega 1",  5,      1,        0,      "Bosch", "GSR180", "TAL-01", "Herramienta eléctrica"),
    ("HERR-002", "HERRAMIENTA", "Llave de impacto",     "Mecánica", 0,        "BUENO", "Bodega 1",  3,      1,        0,      "Makita","IM120", "IMP-22", "Uso profesional"),
    ("INS-001",  "INSUMO",      "Disco de corte 4.5",   "Abrasivos",1,        "NUEVO", "Estante A", 20,     5,        0,      "Truper","DC45","DC-4045", "Consumible"),
    ("INS-002",  "INSUMO",      "Guantes de nitrilo",   "Seguridad",1,        "NUEVO", "Estante B", 100,    20,       0,      "3M",    "N100","GUA-33","Caja de 100"),
    ("HERR-003", "HERRAMIENTA", "Martillo",             "Manual",   0,        "BUENO", "Bodega 2",  8,      1,        0,      "Stanley","STX","MAR-10","Martillo estándar"),
]

cur.executemany("""
    INSERT INTO items
    (codigo, tipo, descripcion, categoria, es_consumible, estado, ubicacion,
     stock, stock_min, gastados, marca, modelo, referencia, observaciones)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
""", items)

conn.commit()
conn.close()

print("✅ Datos de prueba inyectados correctamente.")
