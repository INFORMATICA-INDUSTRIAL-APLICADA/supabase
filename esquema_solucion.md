# 📐 Esquema Solución: Base de Datos Relacional — Tienda Online

Este documento recoge una **solución de referencia comentada** para la práctica de migración y modelado relacional de `ventas_tienda.csv` en **Supabase (PostgreSQL)**.

> **Nota sobre nombres:** Aquí se utilizan nombres en inglés (`snake_case`) para mantener coherencia con las cabeceras del CSV (`order_ref`, `order_date`, `product_sku`, `qty`, `unit_price`), el campo `stock` y los valores de estado (`pending`, `shipped`, `completed`, `cancelled`). Cualquier solución equivalente con nombres coherentes en español (`categorias`, `clientes`, `productos`, `pedidos`, `lineas_pedido`) es igualmente válida.

---

## 🔖 Leyenda de símbolos (estilo Schema Visualizer de Supabase)

| Símbolo | Abreviatura | Significado en Supabase / PostgreSQL |
| :---: | :---: | :--- |
| 🔑 | **PK** | **Primary Key** — Clave primaria única que identifica cada registro. |
| `#` | **ID** | **Identity** — Valor numérico autoincremental generado automáticamente. |
| 🔗 | **FK** | **Foreign Key** — Clave foránea que enlaza con la `PK` de otra tabla *(línea de conexión en el Schema Visualizer)*. |
| ❄️ | **UK** | **Unique Key (`UNIQUE`)** — Clave única; no permite valores duplicados en la columna (o combinación de columnas). |
| ◆ | **NN** | **Not Null** — Campo obligatorio (*rombo relleno* en Supabase); la base de datos rechaza filas sin valor. |
| ◇ | **NULL** | **Nullable** — Campo opcional (*rombo vacío* en Supabase); admite quedar vacío (`NULL`). |
| 🛡️ | **CK** | **Check Constraint** — Regla de validación de dominio que rechaza datos incoherentes. |
| ⚙️ | **DEF** | **Default** — Valor asignado automáticamente si no se indica al insertar. |

---

## 🗺️ Diagrama Entidad-Relación (Schema Visualizer)

El problema se resuelve con **5 tablas** normalizadas que eliminan todas las redundancias del CSV original:

```mermaid
erDiagram
    categories ||--o{ products : "clasifica"
    customers ||--o{ orders : "realiza"
    orders ||--|{ order_items : "contiene"
    products ||--o{ order_items : "aparece en"

    categories {
        int8 id PK
        text name UK "NOT NULL"
        timestamptz created_at "NOT NULL, DEFAULT now()"
    }

    customers {
        int8 id PK
        text name "NOT NULL"
        text email UK "NOT NULL"
        timestamptz created_at "NOT NULL, DEFAULT now()"
    }

    products {
        int8 id PK
        text sku UK "NOT NULL"
        text name "NOT NULL"
        int8 category_id FK "NOT NULL"
        numeric price "NOT NULL, CHECK >= 0"
        int4 stock "NOT NULL, DEFAULT 0, CHECK >= 0"
        timestamptz discontinued_at "NULL"
        timestamptz created_at "NOT NULL, DEFAULT now()"
    }

    orders {
        int8 id PK
        text order_ref UK "NOT NULL"
        int8 customer_id FK "NOT NULL"
        timestamptz order_date "NOT NULL, DEFAULT now()"
        text status "NOT NULL, DEFAULT 'pending', CHECK"
        timestamptz created_at "NOT NULL, DEFAULT now()"
    }

    order_items {
        int8 id PK
        int8 order_id FK "NOT NULL"
        int8 product_id FK "NOT NULL"
        int4 qty "NOT NULL, CHECK > 0"
        numeric unit_price "NOT NULL, CHECK >= 0"
    }
```

---

## 🧱 Definición detallada de tablas (por orden de creación)

Siguiendo la **lógica de dependencias** vista en clase, las tablas se crean en tres niveles: primero los cimientos independientes, después las estructuras con dependencia parcial y, por último, el detalle transaccional.

---

### 🟢 Nivel 1: Los "Cimientos" (Tablas Independientes)

No dependen de ninguna otra tabla. Deben crearse y poblarse en primer lugar.

#### 1. Tabla `categories` *(Categorías)*
Catálogo maestro para agrupar los productos sin repetir ni escribir mal el nombre de cada categoría.

| Columna | Tipo (Supabase) | Restricciones | Default | Comentario |
| :--- | :--- | :--- | :--- | :--- |
| `id` | `int8` *(bigint)* | 🔑 **PK** · ◆ **NN** · `#` **ID** | `identity` | Identificador interno autoincremental. |
| `name` | `text` | ❄️ **UK** · ◆ **NN** | — | Nombre de la categoría. `UK` evita duplicar `"Electrónica"`. |
| `created_at` | `timestamptz` | ◆ **NN** · ⚙️ **DEF** | `now()` | Auditoría: fecha y hora de creación del registro. |

---

#### 2. Tabla `customers` *(Clientes)*
Almacena cada cliente una única vez, evitando duplicar su nombre y correo en cada compra.

| Columna | Tipo (Supabase) | Restricciones | Default | Comentario |
| :--- | :--- | :--- | :--- | :--- |
| `id` | `int8` *(bigint)* | 🔑 **PK** · ◆ **NN** · `#` **ID** | `identity` | Identificador interno del cliente. |
| `name` | `text` | ◆ **NN** | — | Nombre completo del cliente. |
| `email` | `text` | ❄️ **UK** · ◆ **NN** | — | Requisito 2: identifica de forma única a cada cliente. |
| `created_at` | `timestamptz` | ◆ **NN** · ⚙️ **DEF** | `now()` | Auditoría: fecha y hora de alta del cliente. |

---

### 🟡 Nivel 2: Las Estructuras (Dependencia Parcial)

Requieren que ya existan las tablas del Nivel 1 para poder enlazar sus **Foreign Keys**.

#### 3. Tabla `products` *(Productos)*
Representa el catálogo vivo de la tienda: categoría asignada, precio vigente, inventario y estado de comercialización.

| Columna | Tipo (Supabase) | Restricciones | Default | Comentario |
| :--- | :--- | :--- | :--- | :--- |
| `id` | `int8` *(bigint)* | 🔑 **PK** · ◆ **NN** · `#` **ID** | `identity` | Identificador técnico interno del producto. |
| `sku` | `text` | ❄️ **UK** · ◆ **NN** | — | Código único de artículo (*Stock Keeping Unit*, ej. `SKU-001`). Clave natural de negocio. |
| `name` | `text` | ◆ **NN** | — | Nombre comercial del producto. Obligatorio, pero **no `UK`** (puede repetirse entre versiones o variantes). |
| `category_id` | `int8` *(bigint)* | 🔗 **FK** → `categories.id` · ◆ **NN** | — | Relación **1:N**: cada producto pertenece obligatoriamente a una única categoría. |
| `price` | `numeric` *(o `numeric(10,2)`)* | ◆ **NN** · 🛡️ **CK** (`>= 0`) | — | Precio **vigente** en catálogo. Se usa `numeric` (exacto) y nunca `float` para dinero. |
| `stock` | `int4` *(integer)* | ◆ **NN** · 🛡️ **CK** (`>= 0`) · ⚙️ **DEF** | `0` | Unidades disponibles en almacén. No admite valores negativos. |
| `discontinued_at` | `timestamptz` | ◇ **NULL** | `NULL` | **Borrado lógico (*Soft Delete*):** `NULL` si el producto está activo; fecha/hora de baja al descatalogarlo, sin borrar el historial de pedidos ni alterar `stock` o `price`. |
| `created_at` | `timestamptz` | ◆ **NN** · ⚙️ **DEF** | `now()` | Auditoría: fecha y hora de alta del producto. |

* **Acción referencial recomendada:** `category_id → categories.id` con **`ON DELETE RESTRICT`** *(No action)* para impedir borrar cualquier categoría con productos asociados (tanto activos como descatalogados, preservando el histórico de ventas por categoría). Solo podrá eliminarse físicamente una categoría si está vacía (p. ej., creada por error) o si antes se reasignan todos sus productos a otra categoría.

---

#### 4. Tabla `orders` *(Pedidos — Cabecera)*
Registra los datos generales de cada compra (quién compró, cuándo y en qué estado está el pedido), pero **no** los productos concretos.

| Columna | Tipo (Supabase) | Restricciones | Default | Comentario |
| :--- | :--- | :--- | :--- | :--- |
| `id` | `int8` *(bigint)* | 🔑 **PK** · ◆ **NN** · `#` **ID** | `identity` | Identificador interno del pedido. |
| `order_ref` | `text` | ❄️ **UK** · ◆ **NN** | — | Código legible del pedido (`PED-101`, `PED-102`...). Único en todo el sistema. |
| `customer_id` | `int8` *(bigint)* | 🔗 **FK** → `customers.id` · ◆ **NN** | — | Relación **1:N**: un cliente puede hacer muchos pedidos; cada pedido pertenece a un cliente. |
| `order_date` | `timestamptz` | ◆ **NN** · ⚙️ **DEF** | `now()` | Fecha/hora real de la venta (permite importar las fechas históricas del CSV sin perderlas). |
| `status` | `text` | ◆ **NN** · 🛡️ **CK** · ⚙️ **DEF** | `'pending'` | Estado del ciclo de venta: solo `'pending'`, `'shipped'`, `'completed'` o `'cancelled'`. |
| `created_at` | `timestamptz` | ◆ **NN** · ⚙️ **DEF** | `now()` | Auditoría: cuándo se registró el pedido en la base de datos. |

* **Acción referencial recomendada:** `customer_id → customers.id` con **`ON DELETE RESTRICT`** para no perder el histórico de facturación si alguien intenta borrar un cliente.

---

### 🔴 Nivel 3: Los Hechos / Detalle (Dependencia Total)

Conecta múltiples tablas anteriores y **siempre se crea la última**.

#### 5. Tabla `order_items` *(Líneas de Pedido)*
Resuelve la relación **Muchos a Muchos (N:M)** entre `orders` y `products`: un pedido tiene varias líneas (productos) y un mismo producto puede aparecer en muchos pedidos distintos.

| Columna | Tipo (Supabase) | Restricciones | Default | Comentario |
| :--- | :--- | :--- | :--- | :--- |
| `id` | `int8` *(bigint)* | 🔑 **PK** · ◆ **NN** · `#` **ID** | `identity` | Clave primaria sustituta *(alternativa: PK compuesta `(order_id, product_id)`)*. |
| `order_id` | `int8` *(bigint)* | 🔗 **FK** → `orders.id` · ◆ **NN** | — | Pedido al que pertenece esta línea. |
| `product_id` | `int8` *(bigint)* | 🔗 **FK** → `products.id` · ◆ **NN** | — | Producto vendido en esta línea. |
| `qty` | `int4` *(integer)* | ◆ **NN** · 🛡️ **CK** (`> 0`) | `1` | Unidades compradas. Debe ser estrictamente mayor que cero. |
| `unit_price` | `numeric` *(o `numeric(10,2)`)* | ◆ **NN** · 🛡️ **CK** (`>= 0`) | — | **Precio histórico congelado** en el momento de la venta. Independiente de futuros cambios en `products.price`. |

* **Sin `created_at` propio:** Al ser una tabla de detalle dependiente de `orders`, la fecha de creación se asimila a la de la cabecera del pedido *(en el Table Editor de Supabase puede eliminarse la columna `created_at` que propone por defecto; solo tendría sentido conservarla si se permitiera añadir líneas a posteriori a un pedido ya abierto)*.
* **Restricción recomendada adicional:** ❄️ **`UNIQUE (order_id, product_id)`** para evitar que un mismo producto aparezca repetido en dos filas del mismo pedido en lugar de incrementar `qty`.
* **Acciones referenciales recomendadas:**
  * `product_id → products.id`: **`ON DELETE RESTRICT`** (clave del Requisito 1: impide borrar físicamente un producto con ventas históricas).
  * `order_id → orders.id`: **`ON DELETE CASCADE`** (si se elimina un pedido, sus líneas se eliminan con él) o **`ON DELETE RESTRICT`** si se quiere prohibir cualquier borrado físico de pedidos.

---

## 🛡️ Resumen de Check Constraints (Integridad de Dominio)

Expresiones de validación que se configuran en la interfaz de Supabase (*Table Editor → Edit Table / Constraints*):

| Tabla | Nombre sugerido | Expresión `CHECK` | Qué protege |
| :--- | :--- | :--- | :--- |
| `products` | `products_stock_check` | `stock >= 0` | Impide registrar existencias negativas (ej. `-5`). |
| `products` | `products_price_check` | `price >= 0` | Impide precios de catálogo negativos. |
| `orders` | `orders_status_check` | `status IN ('pending', 'shipped', 'completed', 'cancelled')` | Impide estados inventados o con erratas (ej. `'enviado'`). |
| `order_items` | `order_items_qty_check` | `qty > 0` | Impide líneas de pedido con `0` o menos unidades. |
| `order_items` | `order_items_unit_price_check` | `unit_price >= 0` | Impide importes unitarios negativos en una venta. |

---

## 📊 Resultado de la carga manual (`ventas_tienda.csv`)

Así quedan repartidos los datos del CSV original tras normalizarlos (sin duplicar clientes, categorías ni productos):

### `categories` *(3 filas)*
| `id` | `name` |
| :---: | :--- |
| `1` | Electrónica |
| `2` | Hogar y Cocina |
| `3` | Deportes |

### `customers` *(2 filas)*
| `id` | `name` | `email` |
| :---: | :--- | :--- |
| `1` | Ana García | `ana.garcia@ejemplo.es` |
| `2` | Carlos Ruiz | `carlos.ruiz@ejemplo.es` |

### `products` *(4 filas)*
> *Nota:* El CSV histórico no incluye el stock actual, por lo que en `stock` se puede dejar `0` (valor por defecto) o introducir cualquier inventario de ejemplo `>= 0`. En `Auriculares Bluetooth` se guarda el **último precio conocido (`64.99`)** como precio vigente de catálogo.

| `id` | `sku` | `name` | `category_id` | `price` | `stock` *(ej.)* | `discontinued_at` |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: |
| `1` | `SKU-001` | Auriculares Bluetooth | `1` *(Electrónica)* | `64.99` | `10` | `NULL` |
| `2` | `SKU-002` | Ratón Ergonómico | `1` *(Electrónica)* | `29.50` | `15` | `NULL` |
| `3` | `SKU-003` | Cafetera de Goteo | `2` *(Hogar y Cocina)* | `45.00` | `8` | `NULL` |
| `4` | `SKU-004` | Mancuernas 5kg | `3` *(Deportes)* | `34.00` | `20` | `NULL` |

### `orders` *(4 filas)*
> *Nota:* El enunciado indica que el fichero histórico solo contiene ventas cerradas, por lo que estos 4 pedidos se cargan con `status = 'completed'`.

| `id` | `order_ref` | `customer_id` | `order_date` | `status` |
| :---: | :--- | :---: | :--- | :--- |
| `1` | `PED-101` | `1` *(Ana García)* | `2026-11-22 09:15:00+00` | `completed` |
| `2` | `PED-102` | `2` *(Carlos Ruiz)* | `2026-11-22 10:00:00+00` | `completed` |
| `3` | `PED-103` | `1` *(Ana García)* | `2026-11-22 10:20:00+00` | `completed` |
| `4` | `PED-104` | `2` *(Carlos Ruiz)* | `2026-11-22 11:05:00+00` | `completed` |

### `order_items` *(5 filas)*
> *Fíjate en las filas 1 y 5:* ambas apuntan al mismo `product_id = 1` (*Auriculares Bluetooth*), pero conservan su propio `unit_price` histórico (`59.99` en `PED-101` y `64.99` en `PED-104`).

| `id` | `order_id` | `product_id` | `qty` | `unit_price` |
| :---: | :---: | :---: | :---: | :---: |
| `1` | `1` *(PED-101)* | `1` *(Auriculares Bluetooth)* | `1` | `59.99` |
| `2` | `1` *(PED-101)* | `2` *(Ratón Ergonómico)* | `2` | `29.50` |
| `3` | `2` *(PED-102)* | `3` *(Cafetera de Goteo)* | `1` | `45.00` |
| `4` | `3` *(PED-103)* | `4` *(Mancuernas 5kg)* | `1` | `34.00` |
| `5` | `4` *(PED-104)* | `1` *(Auriculares Bluetooth)* | `1` | `64.99` |

---

## 💡 Decisiones clave de diseño comentadas

1. **¿Por qué separar `orders` y `order_items`?**
   En el CSV, `PED-101` aparecía en dos filas repitiendo cliente y fecha porque llevaba dos productos distintos. Separar la cabecera (`orders`) del detalle (`order_items`) resuelve la relación **N:M** y elimina esa redundancia.
2. **¿Por qué guardar el precio en dos sitios (`products.price` y `order_items.unit_price`)?**
   No es redundancia, sino **dos conceptos distintos**: `products.price` es el precio *actual* de venta en la tienda, mientras que `order_items.unit_price` es una "fotografía" del precio *acordado en el momento de la compra*. Si mañana los auriculares suben a `69.99`, `PED-101` seguirá valiendo `59.99` y `PED-104` seguirá valiendo `64.99`.
3. **¿Por qué `numeric` y no `float4`/`float8` para los precios?**
   Los tipos en coma flotante binaria (`float`) introducen imprecisiones de redondeo (p. ej. `0.1 + 0.2 = 0.30000000000000004`). Para dinero e importes contables en PostgreSQL siempre se emplea `numeric`.
4. **¿Cómo se descataloga un producto sin perder historial (`discontinued_at`)?**
   Mediante **borrado lógico (*soft delete*) con fecha de baja**: mientras `discontinued_at IS NULL`, el producto está activo; al descatalogarlo, se guarda la fecha y hora de retirada y las FKs (`ON DELETE RESTRICT`) impiden borrar filas referenciadas en pedidos antiguos.
   * **¿Por qué no usar `stock = NULL` en su lugar?** Mezclaría dos conceptos distintos (inventario físico y estado comercial). Un producto puede retirarse de la venta teniendo aún `stock > 0` (por defecto de fábrica, fin de temporada o una devolución posterior) sin perder el control del almacén.
   * **¿Se modifica `price` al darlo de baja?** No: se conserva el último precio vigente para valorar stock residual o una posible reactivación, evitando poner valores mágicos peligrosos como `0`.
   * *(Alternativa válida más simple: un booleano `is_active` con valor por defecto `true`, aunque pierde la auditoría de cuándo se dio de baja).*
5. **¿Por qué tener `order_date` además de `created_at`?**
   `created_at` es un metadato técnico de auditoría (cuándo se insertó la fila en Supabase), mientras que `order_date` representa la fecha real de negocio en que ocurrió el pedido (fundamental al migrar históricos).
6. **¿Por qué no guardar una columna `total` en `orders` (y cuándo sí se hace)?**
   El importe de un pedido es un dato **derivado** (`SUM(qty * unit_price)` sobre sus `order_items`). No almacenarlo evita inconsistencias si se corrige una línea; más adelante se puede calcular con una consulta SQL, una vista (*View*) o desde Python.
   * **Desnormalización controlada en producción:** en sistemas con gran volumen de lecturas (para listar, ordenar o filtrar pedidos por importe sin hacer `JOIN` + `SUM` cada vez) —o cuando el total incluye gastos de envío, impuestos o descuentos sobre el pedido completo— sí suele guardarse una columna `total`. En ese caso, para no romper la consistencia si cambian las líneas, el valor debe mantenerse sincronizado automáticamente mediante **triggers**, transacciones en el backend o **vistas materializadas** (*regla general: normalizar primero y desnormalizar solo cuando el rendimiento o el negocio lo justifiquen*).
7. **¿Por qué `sku` es ❄️ `UK` y `name` NO debería serlo?**
   * El **nombre comercial (`name`)** es descriptivo y puede repetirse entre versiones o variantes (p. ej., *"Auriculares Bluetooth"* modelo 2025 descatalogado frente a una nueva versión de 2026) o cambiar por marketing. Por eso es obligatorio (**◆ `NN`**), pero **no único**.
   * El **`sku`** (*Stock Keeping Unit*, ej. `SKU-001`) cumple el papel de **clave natural de negocio** (igual que `customer_email` en `customers` y `order_ref` en `orders`), mientras que `id` sigue siendo la **clave técnica interna (`PK`)** para las relaciones (`FK`). Además, usar un código opaco como `SKU-001` en vez de codificar la categoría (como `ELEC-001`) evita tener que cambiarlo si un producto se recategoriza.
   * *(Nota de migración: si el fichero original heredado de la tienda aún no incluía códigos de artículo, en PostgreSQL `sku` puede definirse temporalmente como ❄️ `UK` · ◇ `NULL` —ya que `UNIQUE` admite múltiples `NULL`— hasta codificar todo el catálogo).*
