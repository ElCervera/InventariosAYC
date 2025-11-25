# InventariosAYC

Sistema de inventarios en Python con PySide6 (Qt6) y SQLite.

## Tecnologías
- Python 3.10+
- PySide6 (Qt6) para la GUI
- SQLite como base de datos local
- pandas y openpyxl para exportaciones a Excel
- matplotlib para gráficas del dashboard
- fpdf2 para comprobantes PDF

## Estructura del proyecto
Consulta `inventario_app/` para el código y recursos:
- `main.py`: ventana principal con navegación (Entradas, Salidas, Devoluciones, Dashboard)
- `models/`: conexión SQLite y modelos CRUD
- `controllers/`: controladores base por módulo
- `ui/`: archivos `.ui` (placeholders) para Qt Designer
- `database/`: `schema.sql` y base autogenerada `inventario.db`
- `utils/`: utilidades (PDF, validadores, helpers)
- `reports/templates/`: plantillas de reportes

## Ejecución
1. Instala dependencias:
   ```powershell
   python -m pip install -r inventario_app\requirements.txt
   ```
2. Ejecuta la app:
   ```powershell
   python inventario_app\main.py
   ```

La base de datos se crea automáticamente si no existe.

## Desarrollo
- Edita los `.ui` en Qt Designer y conecta los widgets a los controladores.
- Los modelos CRUD (`insumos`, `proyectos`, `trabajadores`, `movimientos`) están listos para integrarse con la UI.
- Exportaciones a Excel y generación de PDF se añadirán sobre los `utils/`.

## Git
Este repositorio incluye `.gitignore` para ignorar la base de datos local y artefactos comunes.