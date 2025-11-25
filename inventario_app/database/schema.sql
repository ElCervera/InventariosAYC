PRAGMA foreign_keys = ON;

-- ============================
-- INSUMOS
-- ============================
CREATE TABLE IF NOT EXISTS insumos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    unidad TEXT NOT NULL,
    categoria TEXT,
    ubicacion TEXT,
    stock INTEGER NOT NULL DEFAULT 0,
    stock_min INTEGER NOT NULL DEFAULT 0,
    gastados INTEGER NOT NULL DEFAULT 0,
    estado TEXT NOT NULL DEFAULT 'ACTIVO',
    fecha_registro TEXT NOT NULL
);

-- ============================
-- PROYECTOS
-- ============================
CREATE TABLE IF NOT EXISTS proyectos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    descripcion TEXT,
    estado TEXT NOT NULL DEFAULT 'ACTIVO',
    fecha_creacion TEXT NOT NULL,
    fecha_cierre TEXT
);

-- ============================
-- TRABAJADORES
-- ============================
CREATE TABLE IF NOT EXISTS trabajadores (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    cargo TEXT,
    estado TEXT NOT NULL DEFAULT 'ACTIVO',
    fecha_registro TEXT NOT NULL
);

-- ============================
-- MOVIMIENTOS
-- ============================
CREATE TABLE IF NOT EXISTS movimientos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tipo TEXT NOT NULL, -- ENTRADA | SALIDA | DEVOLUCION
    insumo_id INTEGER NOT NULL,
    proyecto_id INTEGER,
    trabajador_id INTEGER,
    cantidad INTEGER NOT NULL,
    fecha TEXT NOT NULL,
    observaciones TEXT,
    FOREIGN KEY (insumo_id) REFERENCES insumos(id),
    FOREIGN KEY (proyecto_id) REFERENCES proyectos(id),
    FOREIGN KEY (trabajador_id) REFERENCES trabajadores(id)
);

-- ============================
-- HISTORIAL STOCK
-- ============================
CREATE TABLE IF NOT EXISTS historial_stock (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    insumo_id INTEGER NOT NULL,
    stock_anterior INTEGER NOT NULL,
    stock_nuevo INTEGER NOT NULL,
    fecha TEXT NOT NULL,
    tipo TEXT NOT NULL,
    FOREIGN KEY (insumo_id) REFERENCES insumos(id)
);
