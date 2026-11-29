from typing import Any, Optional
from db_client import get_supabase_client

# Instanciamos el cliente una sola vez
supabase = get_supabase_client()


# --- 1. LEER TODAS LAS CATEGORÍAS (GET - Tabla Maestra Nivel 1) ---
def obtener_todas_categorias() -> list[dict[str, Any]]:
    print("--- Buscando lista de categorías ---")
    # Equivalente a: SELECT * FROM categories;
    response = supabase.table("categories").select("*").execute()
    return response.data


# --- 2. LEER TODOS LOS CLIENTES (GET - Tabla Maestra Nivel 1) ---
def obtener_todos_clientes() -> list[dict[str, Any]]:
    print("--- Buscando lista de clientes ---")
    # Equivalente a: SELECT * FROM customers;
    response = supabase.table("customers").select("*").execute()
    return response.data


# --- 3. LEER PRODUCTOS ACTIVOS DE UNA CATEGORÍA (GET con Filtro, SIN JOIN) ---
def obtener_productos_por_categoria(category_id: int) -> list[dict[str, Any]]:
    print(f"--- Buscando productos activos de la categoría ID: {category_id} ---")
    # Equivalente a:
    # SELECT * FROM products
    # WHERE category_id = <category_id> AND discontinued_at IS NULL;
    response = (
        supabase.table("products")
        .select("*")
        .eq("category_id", category_id)
        .is_("discontinued_at", None)
        .execute()
    )
    return response.data


# --- 4. INTRODUCIR UN NUEVO PRODUCTO (POST) ---
def crear_nuevo_producto(
    sku: str,
    name: str,
    category_id: int,
    price: float,
    stock: int = 0,
) -> Optional[list[dict[str, Any]]]:
    datos_producto = {
        "sku": sku,
        "name": name,
        "category_id": category_id,
        "price": price,
        "stock": stock,
    }
    try:
        # Equivalente a: INSERT INTO products (...) VALUES (...);
        response = supabase.table("products").insert(datos_producto).execute()
        print("Producto creado con éxito.")
        return response.data
    except Exception as e:
        print(f"Error al crear producto: {e}")
        # Puede fallar por:
        # - FK: category_id no existe en categories
        # - UK: sku duplicado en products
        # - CHECK: price < 0 o stock < 0
        return None


# --- 5. ACTUALIZAR EL STOCK DE UN PRODUCTO POR SKU (PATCH / UPDATE) ---
def actualizar_stock_producto(sku: str, nuevo_stock: int) -> Optional[list[dict[str, Any]]]:
    print(f"--- Actualizando stock de {sku} a {nuevo_stock} ---")
    try:
        # Equivalente a: UPDATE products SET stock = <nuevo_stock> WHERE sku = <sku>;
        response = (
            supabase.table("products")
            .update({"stock": nuevo_stock})
            .eq("sku", sku)
            .execute()
        )
        print("Stock actualizado con éxito.")
        return response.data
    except Exception as e:
        print(f"Error al actualizar stock: {e}")
        # Por ejemplo, si nuevo_stock < 0 (Check Constraint products_stock_check)
        return None


# --- 6. LEER PRODUCTOS ACTIVOS CON NOMBRE DE CATEGORÍA (Ejemplo de JOIN 1:N) ---
def obtener_productos_con_categoria() -> list[dict[str, Any]]:
    print("--- Buscando productos activos junto con su categoría (JOIN) ---")
    # Supabase (PostgREST) resuelve automáticamente la FK category_id -> categories.id
    # Equivalente aproximado a:
    # SELECT p.sku, p.name, p.price, p.stock, c.name
    # FROM products p JOIN categories c ON p.category_id = c.id
    # WHERE p.discontinued_at IS NULL;
    response = (
        supabase.table("products")
        .select("sku, name, price, stock, categories(name)")
        .is_("discontinued_at", None)
        .execute()
    )
    return response.data


# =========================================================================
# TAREAS PROPUESTAS (Funciones pendientes de implementar por el alumno)
# =========================================================================

# --- TODO 1: PEDIDOS DE UN CLIENTE POR EMAIL (JOIN 1:N) ---
def obtener_pedidos_por_email(email: str) -> list[dict[str, Any]]:
    """Devuelve los pedidos (order_ref, order_date, status) del cliente con ese email."""
    raise NotImplementedError("Pendiente de implementar (TODO 1)")


# --- TODO 2: DETALLE COMPLETO DE UN PEDIDO (JOIN MÚLTIPLE N:M) ---
def obtener_detalle_pedido(order_ref: str) -> Optional[dict[str, Any]]:
    """Devuelve un pedido con sus líneas (order_items) y datos del producto (sku, name)."""
    raise NotImplementedError("Pendiente de implementar (TODO 2)")


# --- TODO 3: LÍNEAS CON PRECIO HISTÓRICO DISTINTO AL ACTUAL ---
def obtener_lineas_con_precio_desactualizado() -> list[dict[str, Any]]:
    """Devuelve las líneas de pedido donde unit_price != products.price."""
    raise NotImplementedError("Pendiente de implementar (TODO 3)")


# --- TODO 4: DESCATALOGAR UN PRODUCTO (SOFT DELETE / PATCH) ---
def descatalogar_producto(sku: str) -> Optional[list[dict[str, Any]]]:
    """Asigna la fecha/hora UTC actual a discontinued_at sin borrar el producto."""
    raise NotImplementedError("Pendiente de implementar (TODO 4)")


# --- TODO 5: FACTURACIÓN TOTAL POR CATEGORÍA ---
def obtener_facturacion_por_categoria() -> dict[str, float]:
    """Calcula el importe total vendido por cada categoría solo en pedidos 'completed'."""
    raise NotImplementedError("Pendiente de implementar (TODO 5)")


# --- TODO 6: CREAR UN PEDIDO COMPLETO EN 2 PASOS (POST) ---
def crear_pedido_completo(
    order_ref: str,
    customer_id: int,
    items: list[dict[str, Any]],
) -> Optional[dict[str, Any]]:
    """Inserta cabecera en orders, añade líneas en order_items con precio vigente y descuenta stock.

    Ejemplo de items: [{"sku": "SKU-002", "qty": 1}, {"sku": "SKU-004", "qty": 2}]
    """
    raise NotImplementedError("Pendiente de implementar (TODO 6)")
