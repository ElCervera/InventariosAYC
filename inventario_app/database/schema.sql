PRAGMA foreign_keys = ON;

-- =========================
-- Tabla: items (insumos + herramientas)
-- =========================
CREATE TABLE IF NOT EXISTS items (
    item_id INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo TEXT UNIQUE,                 -- id/código opcional (item_id antes)
    tipo TEXT NOT NULL,                 -- 'HERRAMIENTA' o 'INSUMO'
    descripcion TEXT NOT NULL,
    categoria TEXT,
    es_consumible INTEGER NOT NULL DEFAULT 0, -- 0/1
    estado TEXT NOT NULL DEFAULT 'BUENO',
    ubicacion TEXT,
    stock INTEGER NOT NULL DEFAULT 0,
    stock_min INTEGER NOT NULL DEFAULT 0,
    gastados INTEGER NOT NULL DEFAULT 0,
    marca TEXT,
    modelo TEXT,
    referencia TEXT,
    observaciones TEXT,
    fecha_registro TEXT DEFAULT CURRENT_TIMESTAMP,
    activo INTEGER NOT NULL DEFAULT 1
);

CREATE INDEX IF NOT EXISTS idx_items_tipo ON items(tipo);
CREATE INDEX IF NOT EXISTS idx_items_descripcion ON items(descripcion);

-- =========================
-- Tabla: proyectos
-- =========================
CREATE TABLE IF NOT EXISTS proyectos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    descripcion TEXT,
    fecha_creacion TEXT DEFAULT CURRENT_TIMESTAMP,
    estado TEXT NOT NULL DEFAULT 'ACTIVO'
);

-- =========================
-- Tabla: trabajadores
-- =========================
CREATE TABLE IF NOT EXISTS trabajadores (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    cedula TEXT,
    cargo TEXT,
    fecha_registro TEXT DEFAULT CURRENT_TIMESTAMP,
    estado TEXT NOT NULL DEFAULT 'ACTIVO'
);

-- =========================
-- Tabla: numeracion
-- controla números para ENTRADA y SALIDA
-- =========================
CREATE TABLE IF NOT EXISTS numeracion (
    tipo TEXT PRIMARY KEY,  -- 'ENTRADA' / 'SALIDA'
    ultimo_nro INTEGER NOT NULL DEFAULT 0
);
INSERT OR IGNORE INTO numeracion (tipo, ultimo_nro) VALUES ('ENTRADA', 0);
INSERT OR IGNORE INTO numeracion (tipo, ultimo_nro) VALUES ('SALIDA', 0);
INSERT OR IGNORE INTO numeracion (tipo, ultimo_nro) VALUES ('DEVOLUCION', 0);

-- Reiniciar el contador de SALIDA a 0 según lo solicitado por el usuario.
UPDATE numeracion SET ultimo_nro = 0 WHERE tipo = 'SALIDA';

-- =========================
-- Tabla: comprobantes (cabecera)
-- =========================
CREATE TABLE IF NOT EXISTS comprobantes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tipo TEXT NOT NULL,                -- 'ENTRADA','SALIDA','DEVOLUCION'
    numero TEXT NOT NULL UNIQUE,       -- 'ENTR-001', 'SAL-001', 'SAL-001-DEV'
    fecha TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    proyecto_id INTEGER,
    trabajador_id INTEGER,
    usuario TEXT,
    referencia TEXT,
    estado TEXT NOT NULL DEFAULT 'VALIDO',
    ref_comprobante_id INTEGER,        -- FK al SAL original si es DEVOLUCION
    nota TEXT,
    FOREIGN KEY (proyecto_id) REFERENCES proyectos(id),
    FOREIGN KEY (trabajador_id) REFERENCES trabajadores(id),
    FOREIGN KEY (ref_comprobante_id) REFERENCES comprobantes(id)
);

CREATE INDEX IF NOT EXISTS idx_comprobantes_tipo_fecha ON comprobantes(tipo, fecha);

-- =========================
-- Tabla: comprobante_items (líneas)
-- =========================
CREATE TABLE IF NOT EXISTS comprobante_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    comprobante_id INTEGER NOT NULL,   -- FK a comprobantes.id
    item_id INTEGER,                   -- FK a items.id (puede ser NULL si solo descripción)
    descripcion TEXT NOT NULL,
    cantidad INTEGER NOT NULL,
    cantidad_devuelta INTEGER NOT NULL DEFAULT 0, -- acumulado de lo devuelto (opcional)
    unidad TEXT,
    costo_unitario REAL,
    observaciones TEXT,
    es_consumible INTEGER NOT NULL DEFAULT 0,
    fecha_devolucion TEXT,             -- en líneas de DEVOLUCION
    linea_origen_id INTEGER,           -- referencia a la línea original si aplica
    FOREIGN KEY (comprobante_id) REFERENCES comprobantes(id),
    FOREIGN KEY (item_id) REFERENCES items(id),
    FOREIGN KEY (linea_origen_id) REFERENCES comprobante_items(id)
);

CREATE INDEX IF NOT EXISTS idx_items_por_comprobante ON comprobante_items(comprobante_id);
CREATE INDEX IF NOT EXISTS idx_items_por_item ON comprobante_items(item_id);

-- =========================
-- Tabla: movimientos (audit trail)
-- =========================
CREATE TABLE IF NOT EXISTS movimientos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tipo TEXT NOT NULL,  -- 'ENTRADA','SALIDA','DEVOLUCION','AJUSTE'
    comprobante_id INTEGER,
    item_id INTEGER,
    proyecto_id INTEGER,
    trabajador_id INTEGER,
    cantidad INTEGER,
    fecha TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    observaciones TEXT,
    FOREIGN KEY (comprobante_id) REFERENCES comprobantes(id),
    FOREIGN KEY (item_id) REFERENCES items(id),
    FOREIGN KEY (proyecto_id) REFERENCES proyectos(id),
    FOREIGN KEY (trabajador_id) REFERENCES trabajadores(id)
);

CREATE INDEX IF NOT EXISTS idx_movimientos_item ON movimientos(item_id);

-- =========================
-- Tabla: historial_stock (registro puntual de cambios de stock)
-- =========================
CREATE TABLE IF NOT EXISTS historial_stock (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_id INTEGER NOT NULL,
    stock_anterior INTEGER NOT NULL,
    stock_nuevo INTEGER NOT NULL,
    fecha TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    motivo TEXT,
    FOREIGN KEY (item_id) REFERENCES items(id)
);

CREATE INDEX IF NOT EXISTS idx_historial_item ON historial_stock(item_id);
