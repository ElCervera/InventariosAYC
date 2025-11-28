# inventario_app/test_comprobantes.py
from models.comprobantes_model import ComprobantesModel
from models.items_model import ItemsModel

cm = ComprobantesModel()
im = ItemsModel()

print("\n=== PREPARAR ITEM DE PRUEBA ===")
# crear un item si no existe
items = im.search("PRUEBA_TEST", limit=1)
if not items:
    new_id = im.create(descripcion="PRUEBA_TEST", tipo="INSUMO", categoria="PRUEBA", es_consumible=0, stock=0, stock_min=0)
    print("Item creado:", new_id)
    item_id = new_id
else:
    item_id = items[0][0]
    print("Item existente:", item_id)

print("\n=== TEST: Crear ENTRADA ===")
num1 = cm.crear_comprobante("ENTRADA", None, None, "tester", "test ref", [
    {"item_id": item_id, "descripcion": "PRUEBA_TEST", "cantidad": 5}
])
print("Entrada creada:", num1)

print("\n=== TEST: Crear SALIDA ===")
num2 = cm.crear_comprobante("SALIDA", None, None, "tester", "test ref", [
    {"item_id": item_id, "descripcion": "PRUEBA_TEST", "cantidad": 2}
])
print("Salida creada:", num2)

print("\n=== TEST: DEVOLUCIÓN PARCIAL ===")
dev1 = cm.agregar_devolucion_a_salida(num2, [
    {"item_id": item_id, "cantidad": 1, "observaciones": "Prueba devolucion", "es_consumible": 0}
], usuario="tester")
print("Devolución creada:", dev1)

print("\n=== TEST: DEVOLUCIÓN PARCIAL 2 ===")
dev2 = cm.agregar_devolucion_a_salida(num2, [
    {"item_id": item_id, "cantidad": 1, "observaciones": "Segunda devolución", "es_consumible": 0}
], usuario="tester")
print("Segunda devolución agregada:", dev2)

# mostrar detalle final
print("\n=== DETALLE SALIDA ===")
print(cm.get_comprobante_by_numero(num2))

print("\n=== DETALLE DEV ===")
print(cm.get_comprobante_by_numero(dev1))
