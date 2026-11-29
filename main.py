import crud


def main() -> None:
    # 1. Consultar categorías (tabla maestra Nivel 1)
    categorias = crud.obtener_todas_categorias()
    print(f"Categorías encontradas: {len(categorias)}")
    for cat in categorias:
        print(f"- ID: {cat['id']} | Nombre: {cat['name']}")

    print("\n" + "=" * 40 + "\n")

    # 2. Consultar clientes (tabla maestra Nivel 1)
    clientes = crud.obtener_todos_clientes()
    print(f"Clientes encontrados: {len(clientes)}")
    for cli in clientes:
        print(f"- ID: {cli['id']} | Nombre: {cli['name']} | Email: {cli['email']}")

    print("\n" + "=" * 40 + "\n")

    # 3. Crear un nuevo producto en la categoría 1 (Electrónica)
    # Nota: si se ejecuta dos veces, fallará la segunda vez por restricción UK en sku
    nuevo_producto = crud.crear_nuevo_producto(
        sku="SKU-005",
        name="Teclado Mecánico",
        category_id=1,
        price=79.90,
        stock=12,
    )
    if nuevo_producto:
        print(f"Datos guardados: {nuevo_producto}")

    print("\n" + "=" * 40 + "\n")

    # 4. Actualizar el stock de un producto usando su clave de negocio (sku)
    actualizado = crud.actualizar_stock_producto("SKU-005", 15)
    if actualizado:
        print(f"Producto actualizado: {actualizado}")

    print("\n" + "=" * 40 + "\n")

    # 5. Listar productos activos de la categoría 1 (sin JOIN: solo columnas de products)
    productos = crud.obtener_productos_por_categoria(1)
    if not productos:
        print("No hay productos activos en esta categoría.")
    else:
        for prod in productos:
            print(
                f"- [{prod['sku']}] {prod['name']} | "
                f"Precio: {prod['price']} € | Stock: {prod['stock']} | "
                f"Cat ID: {prod['category_id']}"
            )

    print("\n" + "=" * 40 + "\n")

    # 6. Ejemplo de JOIN: listar productos activos mostrando el nombre de su categoría
    catalogo = crud.obtener_productos_con_categoria()
    for prod in catalogo:
        categoria = (prod.get("categories") or {}).get("name", "Sin categoría")
        print(
            f"- [{prod['sku']}] {prod['name']} ({categoria}) | "
            f"Precio: {prod['price']} € | Stock: {prod['stock']}"
        )

    # =========================================================================
    # TAREAS PROPUESTAS (implementa las funciones en crud.py y descomenta aquí)
    # =========================================================================
    #
    # TODO 1 (JOIN 1:N - orders + customers):
    #   Dado el email de un cliente, mostrar todos sus pedidos (order_ref, order_date, status).
    # pedidos_ana = crud.obtener_pedidos_por_email("ana.garcia@ejemplo.es")
    #
    # TODO 2 (JOIN múltiple N:M - orders -> order_items -> products):
    #   Mostrar cada línea de PED-101 (sku, nombre, qty, unit_price, subtotal)
    #   y calcular el importe total del pedido en Python.
    # detalle = crud.obtener_detalle_pedido("PED-101")
    #
    # TODO 3 (Histórico de precios - order_items + products):
    #   Detectar en qué líneas de pedido unit_price difiere de products.price (caso SKU-001).
    # cambios_precio = crud.obtener_lineas_con_precio_desactualizado()
    #
    # TODO 4 (Borrado lógico / Soft Delete - PATCH en products):
    #   Descatalogar un producto asignando fecha UTC a discontinued_at (sin DELETE)
    #   y comprobar que desaparece del catálogo activo pero sigue en pedidos antiguos.
    # crud.descatalogar_producto("SKU-005")
    #
    # TODO 5 (Agregación en Python - order_items -> products -> categories):
    #   Calcular la facturación total por categoría en pedidos con status = "completed".
    # facturacion = crud.obtener_facturacion_por_categoria()
    #
    # TODO 6 (Alta en 2 pasos - POST en orders y order_items):
    #   Crear PED-105 para un cliente existente, insertar sus líneas con el precio
    #   vigente de cada producto y descontar las unidades de stock.
    # crud.crear_pedido_completo("PED-105", 1, [{"sku": "SKU-002", "qty": 1}])


if __name__ == "__main__":
    main()
