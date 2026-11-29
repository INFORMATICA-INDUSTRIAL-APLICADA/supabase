# 🚀 Introducción: Backend as a Service y Supabase

Antes de empezar a escribir código, es fundamental entender las herramientas que vamos a utilizar y por qué facilitan el desarrollo de aplicaciones modernas.

## 1. ¿Qué es un BaaS (Backend as a Service)?

Tradicionalmente, para crear una aplicación necesitabas configurar un servidor, instalar una base de datos, programar una API para comunicarse con ella, gestionar la seguridad, los usuarios, etc. Todo esto requería mucho tiempo y conocimientos avanzados de administración de sistemas.

Un **BaaS** es un servicio en la nube que te ofrece toda esa infraestructura **ya configurada y lista para usar**. Incluye:

*   Base de datos.
*   Autenticación de usuarios.
*   APIs instantáneas.
*   Almacenamiento de archivos.

**La ventaja:** Te permite centrarte en programar la lógica de tu aplicación (frontend o scripts), delegando toda la complejidad del servidor a la nube.

## 2. ¿Qué es Supabase? ⚡

Supabase se define como **"La alternativa Open Source a Firebase"** y es una de las plataformas BaaS más populares de la actualidad.

A diferencia de otras soluciones que utilizan bases de datos propietarias ("cajas negras"), Supabase está construida sobre **PostgreSQL**, una de las bases de datos relacionales (SQL) más potentes y estandarizadas del mundo.

### ¿Por qué lo usamos en esta práctica?

Lo que hace a Supabase ideal para los desarrolladores es su capacidad de **generar APIs automáticamente**:

1.  Creas una tabla en la base de datos (ej: `alumnos`).
2.  Automáticamente, Supabase genera una **API REST** segura para esa tabla.
3.  Desde tu código (Python, JS, etc.) puedes leer, escribir y borrar datos inmediatamente sin necesidad de programar un backend manual.

## 3. ¿Qué es una API REST? 🌐

Imagina que tu base de datos habla un idioma (SQL) y tu script de Python habla otro. Para que se entiendan, necesitamos un traductor universal: eso es la **API**.

**API REST** (Representational State Transfer) es el estándar mundial para que programas se comuniquen a través de internet. Funciona como un **camarero en un restaurante**:
1.  **Tú (El Cliente/Python):** Pides algo mirando la carta (la documentación).
2.  **El Camarero (La API):** Toma tu nota, la lleva a la cocina (Base de Datos) y vuelve con el plato.
3.  **La Cocina (Supabase):** Prepara lo que has pedido sin que tú tengas que saber cómo funcionan los fogones.

Al usar una API REST, tu código Python de forma transparente utilizará **4 verbos HTTP** (acciones) para manipular los datos. Supabase traduce automáticamente estos verbos a SQL:

*   **GET:** Dame información (Leer / `SELECT`).
*   **POST:** Toma nueva información (Crear / `INSERT`).
*   **PATCH / PUT:** Modifica información existente (Actualizar / `UPDATE`).
*   **DELETE:** Elimina información (Borrar / `DELETE`).

---

## 🛠 Arquitectura de la Práctica

En este taller simularemos una arquitectura de aplicación moderna:

1.  **La Nube (Supabase):** Donde residirán nuestros datos (PostgreSQL).
2.  **El Cliente (Python):** Nuestro script actuará como una aplicación que se conecta a la nube para consultar y modificar información en tiempo real, utilizando las credenciales de seguridad del proyecto.

### Fase 1: Registro (Login con GitHub)

1.  Accede a **[supabase.com](https://supabase.com)**.
2.  Haz clic en el botón verde **"Start your project"** (situado arriba a la derecha).
3.  En la pantalla de acceso, selecciona **"Continue with GitHub"**.
    *   *Nota: Si no has iniciado sesión en GitHub en tu navegador, se te pedirán tus credenciales.*
    *   *Si es la primera vez, GitHub solicitará permiso. Haz clic en **"Authorize supabase"**.*
4.  **Solo para cuentas nuevas:** Es posible que Supabase pida confirmar algunos datos básicos. Acepta la configuración por defecto hasta llegar al Panel de Control (Dashboard).

---

### Fase 2: Crear el Proyecto (La Base de Datos)

Una vez dentro del Dashboard (que aparecerá vacío):

1.  Haz clic en el botón verde **"New Project"**.
2.  Selecciona una **Organización** (por defecto aparecerá tu nombre de usuario).
3.  Completa el formulario de creación:
    *   **Name:** `Practica-SQL` (o el nombre que prefieras).
    *   **Database Password:** **¡Importante!**
        *   Supabase requiere una contraseña segura.
        *   Recomendación: Haz clic en **"Generate a password"**, cópiala y guárdala temporalmente en un bloc de notas (aunque principalmente usaremos las API Keys).
    *   **Region:** Selecciona **"Europe (Frankfurt)"** o "London" para obtener mejor latencia desde España.
    *   **Pricing Plan:** Asegúrate de que esté marcado **"Free ($0/month)"**.
4.  Haz clic en **"Create new project"**.

¡Listo! Una vez que el proyecto esté activo (indicador en verde), ya tienes todo preparado para empezar a diseñar las tablas.

---

## 🏗️ Sesión 1: Migración y Modelado Relacional de una Tienda Online

En esta primera sesión no escribiremos ni una línea de código Python ni SQL. Nuestro objetivo es pensar como **Arquitectos de Datos** y **diseñar e implementar una base de datos relacional desde cero utilizando la interfaz web de Supabase**.

Antes de crear nada en la nube, es vital entender el problema que queremos resolver. Si la estructura de la base de datos es mala, la aplicación será mala, por muy bien que programes.

### 1. Contexto del problema y Datos de partida (`ventas_tienda.csv`)

Una pequeña tienda online ha estado registrando sus primeras ventas en una hoja de cálculo única (`ventas_tienda.csv`). A medida que el negocio crece, este sistema plano empieza a generar problemas graves: datos de clientes duplicados, dificultad para gestionar el catálogo de productos y pérdida de trazabilidad cuando cambian los precios.

Tu objetivo en esta primera fase es normalizar la información para eliminar redundancias y garantizar la integridad de los datos. Descarga o copia el siguiente registro histórico de ventas:

```csv
order_ref,order_date,customer_name,customer_email,product_sku,product_name,category_name,qty,unit_price
PED-101,2026-11-22 09:15:00,Ana García,ana.garcia@ejemplo.es,SKU-001,Auriculares Bluetooth,Electrónica,1,59.99
PED-101,2026-11-22 09:15:00,Ana García,ana.garcia@ejemplo.es,SKU-002,Ratón Ergonómico,Electrónica,2,29.50
PED-102,2026-11-22 10:00:00,Carlos Ruiz,carlos.ruiz@ejemplo.es,SKU-003,Cafetera de Goteo,Hogar y Cocina,1,45.00
PED-103,2026-11-22 10:20:00,Ana García,ana.garcia@ejemplo.es,SKU-004,Mancuernas 5kg,Deportes,1,34.00
PED-104,2026-11-22 11:05:00,Carlos Ruiz,carlos.ruiz@ejemplo.es,SKU-001,Auriculares Bluetooth,Electrónica,1,64.99
```

### 2. Diseño "En Papel": Requisitos del sistema 📝

Olvida el ordenador un momento. Coge un folio. Antes de crear las tablas en Supabase, analiza los datos del CSV y ten en cuenta las siguientes reglas de negocio de la tienda:

1.  **Catálogo y stock:** Cada producto se identifica de forma única por su código de artículo (`sku`) y pertenece a una única categoría. Además de su nombre comercial y precio vigente, la tienda necesita controlar las unidades disponibles en almacén (`stock`) y poder retirar productos descatalogados sin borrar el historial de pedidos antiguos en los que aparecían.
2.  **Clientes:** Los clientes se identifican de forma única por su correo electrónico.
3.  **Pedidos, estados y precios:**
    *   Un pedido puede incluir uno o varios productos distintos, y un mismo producto puede venderse en múltiples pedidos.
    *   Aunque el fichero histórico solo contiene ventas cerradas, la nueva base de datos debe registrar el **estado** en el que se encuentra cada pedido (`pending`, `shipped`, `completed`, `cancelled`).
    *   El precio de un producto en el catálogo puede actualizarse con el tiempo, pero **las modificaciones de precio futuras nunca deben alterar el importe de los pedidos ya realizados** *(fíjate en el precio de los Auriculares Bluetooth en `PED-101` y `PED-104`)*.
4.  **Auditoría:** Todas las entidades principales deben registrar la fecha y hora en la que fueron creadas.

---

### 🕒 Pausa para diseño
*Discutid en grupos cómo estructuraríais las tablas antes de pasar a Supabase: identificad las tablas necesarias, sus columnas, los tipos de datos adecuados en PostgreSQL y las restricciones estructurales (`Primary Key`, `Foreign Key`, `Unique`, `Not Null`, valores por defecto).*
*¿Cómo modelamos que un pedido tenga varios productos? ¿Cómo evitamos que cambiar el precio de un producto altere los pedidos pasados?*

---

### 3. Implementación en Supabase: La Lógica de Dependencias 🔗

Llega el momento de trasladar vuestro diseño en papel a la nube utilizando el **Table Editor** de Supabase (sin escribir SQL). Pero cuidado: en las Bases de Datos Relacionales, **el orden de los factores SÍ altera el producto.**

No podéis crear las tablas aleatoriamente. Existe una regla de oro llamada **Integridad Referencial**:
> *"No puedes vincular un dato a algo que todavía no existe."*

Para tener éxito, debéis construir vuestra base de datos siguiendo una jerarquía lógica, desde los "cimientos" hasta el "tejado".

#### Estrategia de Creación (Niveles de Dependencia)

Mirad vuestro diseño en papel y clasificad vuestras tablas en estos tres niveles antes de empezar a crear nada en el Dashboard:

*   **🟢 Nivel 1: Los "Cimientos" (Tablas Independientes)**
    Son aquellas tablas que **no necesitan datos de nadie más** para existir.
    *   Suelen ser los **Catálogos** o **Entidades Maestras** (ej: categorías, clientes).
    *   *Preguntaos:* ¿Puedo rellenar una fila de esta tabla sin tener que mirar otra tabla? Si la respuesta es SÍ, esta va primero.
*   **🟡 Nivel 2: Las Estructuras (Dependencia Parcial)**
    Son tablas que necesitan que existan las del Nivel 1.
    *   Usan **Foreign Keys (FK)** para apuntar a los "Cimientos" (ej: productos que pertenecen a una categoría, o pedidos asociados a un cliente).
*   **🔴 Nivel 3: Los Hechos / Detalle (Dependencia Total)**
    Es el "tejado" de la casa. Son las tablas transaccionales o intermedias donde se conectan varias entidades.
    *   Suelen conectar múltiples tablas de los niveles anteriores (ej: las líneas de detalle que relacionan cada pedido con sus productos).
    *   Estas tablas **SIEMPRE se crean las últimas**.

---

#### 💥 El Error del Principiante (Ejemplo de Fracaso)

Para que entendáis la importancia de esto, imaginad que intentáis construir la casa por el tejado.

**Situación:** Un alumno intenta crear la tabla de líneas de pedido **lo primero de todo**, porque es donde ve el grueso de los datos del CSV.

1.  Crea la tabla y añade la columna `product_id` (o `order_id`) para saber qué producto se vendió en qué pedido.
2.  Intenta crear el vínculo (**Foreign Key**) para conectar esa columna con la tabla de productos o de pedidos.
3.  **Resultado:** Supabase le dará un error bloqueante.
    *   *¿Por qué?* Porque la tabla destino **aún no existe**.
    *   El sistema no puede validar la integridad de los datos si el destino del vínculo es el vacío.

**Conclusión:** Si os encontráis errores al crear las relaciones (FK), deteneos y pensad: *¿Estoy intentando referenciar una tabla que aún no he creado?*

> **🔐 Ojo con Row Level Security (RLS):** Al crear cada tabla en el *Table Editor* de Supabase, la casilla **Enable Row Level Security (RLS)** viene marcada por defecto. **Para esta práctica docente sin login de usuarios, desmárcala en las 5 tablas** *(en entornos reales de producción se mantiene activada configurando políticas de acceso por usuario)*. Si la dejas activa sin políticas, en la Sesión 2 las consultas desde Python devolverán listas vacías (`[]`) o error de permisos al insertar.

---

### 4. Reglas de validación (Integridad de dominio) 🛡️

La base de datos debe rechazar automáticamente cualquier intento de insertar datos incoherentes, incluso si alguien los introduce a mano desde el editor. Investiga en la interfaz web de Supabase cómo añadir reglas de validación (*Check Constraints*) para garantizar que:

*   El **stock** de un producto nunca pueda ser negativo.
*   La **cantidad** de unidades en una línea de pedido sea siempre mayor que cero.
*   Los **precios** (tanto en catálogo como en pedidos) no admitan valores negativos.
*   El **estado de un pedido** solo acepte valores válidos del ciclo de venta (`pending`, `shipped`, `completed`, `cancelled`).

---

### 5. Validación: Carga Manual y Verificación Visual 🧪

Una vez tengáis todas las tablas creadas, relacionadas y con sus restricciones configuradas:

1.  **Carga de datos (`ventas_tienda.csv`):** Introduce manualmente en tus tablas toda la información contenida en el CSV siguiendo el mismo orden lógico de dependencias (primero Nivel 1, luego Nivel 2 y finalmente Nivel 3), asegurando que los datos queden repartidos de forma coherente y sin duplicidades.
2.  **Pruebas de robustez:**
    *   Prueba a insertar un valor inválido en el *Table Editor* —por ejemplo, un `stock` de `-5`, una cantidad de `0` o un estado no permitido— para comprobar que Supabase bloquea la operación gracias a tus *Check Constraints*.
    *   Comprueba la integridad referencial: ¿te deja el sistema asignar un producto a una categoría inexistente o un pedido a un cliente fantasma? (No debería).
3.  **Verificación visual:** Abre el **Schema Visualizer** de Supabase para comprobar que el diagrama entidad-relación refleje correctamente todas las conexiones entre tus tablas.

Si vuestro diseño supera estas pruebas, estáis listos para la siguiente sesión.

---

## 🐍 Sesión 2: Conexión con Python

Una vez diseñada la base de datos en la nube, es hora de convertirnos en **"El Cliente"**. Vamos a crear un script en Python que interactúe con Supabase para leer y escribir datos automáticamente.

### 📂 Estructura del Proyecto

Organizaremos nuestro código en módulos para mantenerlo limpio:

```text
practica_tienda/
│
├── secrets.json          # 🔐 Tus llaves de acceso (NO SUBIR A GITHUB)
├── db_client.py          # 🔌 Configuración y conexión (El "Camarero")
├── crud.py               # 🧠 Lógica de negocio (Funciones)
└── main.py               # ▶️ Script principal de ejecución
```

### 1. Seguridad: Obtener las credenciales y crear `secrets.json`
Nunca debemos escribir contraseñas directamente en el código (`hardcoding`), especialmente si vamos a usar Git. Usaremos un archivo de configuración externo en formato JSON.

**Cómo obtener las credenciales en Supabase:**
1.  En el menú lateral izquierdo del panel de tu proyecto, dirígete al icono de engranaje **(Project Settings)** situado en la parte inferior.
2.  En el submenú, accede a **"Data API"** / **"API Keys"** (en versiones anteriores del panel aparece agrupado como **"API"**).
3.  Aquí encontrarás los datos necesarios para tu archivo `secrets.json`:
    *   **Project URL:** Copia la URL (comienza por `https://...supabase.co`).
    *   **Project API Keys:** Copia la clave pública para clientes (`anon` / `publishable`).
    *   *(Nota: Ignora siempre la clave administrativa `service_role` / `secret` y nunca la pongas en scripts cliente ni en GitHub).*

**Contenido de `secrets.json`:**

```json
{
  "supabase": {
    "project_url": "https://tu-proyecto.supabase.co",
    "api_key": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
  }
}
```

> **⚠️ IMPORTANTE:** Añade `secrets.json` a tu archivo `.gitignore` para evitar que tus credenciales sean públicas en internet.
>
> **🔓 Recordatorio antes de ejecutar Python (RLS):** Asegúrate de haber **deshabilitado Row Level Security (RLS)** en tus 5 tablas desde el *Table Editor* de Supabase (*Disable RLS*). Si al ejecutar `main.py` las consultas devuelven `[]` o falla el `INSERT`/`UPDATE` con un error de *row-level security policy*, es que alguna tabla todavía tiene RLS activado.

### 2. El Conector (`db_client.py`)
Este script se encarga de leer el archivo de secretos e inicializar la conexión. Es el equivalente a "contratar al camarero" en nuestra analogía de API REST. Utiliza la librería oficial de Supabase.

### 3. Operaciones CRUD (Create, Read, Update, Delete)
En el archivo `crud.py` definimos las funciones que nuestra aplicación necesita, traduciendo acciones de Python a consultas de Supabase sobre el esquema de la tienda online (ver [esquema_solucion.md](esquema_solucion.md)):

#### A. Leer Tablas Maestras (GET)
Obtenemos las categorías o clientes registrados en el Nivel 1.
*   **Código:** `supabase.table('categories').select("*").execute()`
*   **SQL equivalente:** `SELECT * FROM categories;`

#### B. Insertar un Nuevo Producto (POST)
Registramos un nuevo artículo en el catálogo (`products`).
*   **Código:** `supabase.table('products').insert(datos_producto).execute()`
*   **SQL equivalente:** `INSERT INTO products (sku, name, category_id, price, stock) VALUES (...);`
*   **Ojo al dato:** Aquí aplican todas las reglas de la Sesión 1: si `category_id` no existe (**FK**), si `sku` está repetido (**UK**) o si `price`/`stock` son negativos (**CHECK**), Supabase rechazará la operación y Python capturará el error.

#### C. Actualizar el Stock por SKU (PATCH / UPDATE)
Modificamos el inventario de un producto localizándolo por su clave natural de negocio (`sku`).
*   **Código:** `supabase.table('products').update({"stock": 15}).eq("sku", "SKU-005").execute()`
*   **SQL equivalente:** `UPDATE products SET stock = 15 WHERE sku = 'SKU-005';`

#### D. Leer Productos con su Categoría (Ejemplo de JOIN 1:N)
La tabla `products` solo guarda `category_id`, no el nombre de la categoría. Gracias a la Foreign Key configurada en la Sesión 1, Supabase permite resolver el "join" automáticamente en la misma consulta:
*   **Código:**
    ```python
    supabase.table("products") \
        .select("sku, name, price, stock, categories(name)") \
        .is_("discontinued_at", None) \
        .execute()
    ```

### 4. Ejecución y Tareas Propuestas (`main.py`)
El script principal orquesta las operaciones de ejemplo:
1.  Se conecta a Supabase leyendo `secrets.json`.
2.  Consulta las tablas maestras (`categories` y `customers`).
3.  Da de alta un nuevo producto (`SKU-005`) y actualiza su `stock`.
4.  Consulta los productos activos de una categoría (primero sin JOIN y después con el ejemplo de JOIN `products` → `categories`).
5.  Al final de `main.py` encontrarás una lista comentada de **tareas propuestas (`TODO 1` a `TODO 6`)** para investigar JOINs múltiples (`orders` → `order_items` → `products`), histórico de precios, *soft delete* (`discontinued_at`), facturación por categoría y creación de pedidos completos.

---

## 🔐 De la práctica a la vida real: Autenticación, Autorización y RLS

En esta práctica hemos **desactivado RLS** y accedido directamente con la clave pública (`anon` / `publishable`) sin iniciar sesión de usuario. Eso es aceptable **únicamente en este laboratorio**, porque cada alumno trabaja en su propio proyecto aislado con datos ficticios y el objetivo es centrarnos en el modelado relacional y la API REST.

> **📧 Aviso sobre el correo de *Security Advisor*:** Supabase te enviará automáticamente un aviso por correo alertando de que tienes tablas públicas con RLS desactivado. No te asustes: es un recordatorio real de que **en una aplicación en producción nunca se dejan tablas abiertas así**. *(Además, recuerda que el plan gratuito pausa los proyectos tras 7 días sin actividad; si retomas la práctica la semana siguiente, solo tendrás que pulsar **Restore** en el panel).*

### 1. Dos conceptos que nunca son lo mismo: AuthN vs. AuthZ

*   **Autenticación (*AuthN*) — ¿Quién eres?** Verifica la identidad de la persona (email/contraseña, Google/GitHub OAuth, biometría). En Supabase lo gestiona automáticamente el esquema interno **`auth.users`** aplicando lo que ya vimos en el **Tema 5**: guarda únicamente el **hash criptográfico + sal (*salt*)** con un algoritmo lento (como `bcrypt`), jamás la contraseña en texto plano. Tras verificar las credenciales, emite un pase de sesión firmado llamado **JWT**.
*   **Autorización (*AuthZ*) — ¿Qué tienes permiso para hacer?** Decide qué filas puede leer, insertar o modificar ese usuario ya identificado. En Supabase se define mediante políticas **Row Level Security (RLS)** directamente en PostgreSQL bajo el principio ***Deny by Default***: si no hay una regla que lo autorice explícitamente, el acceso queda bloqueado.

### 2. ¿Qué es un JWT? Conectando con el Tema 5 de Criptografía 🎟️

Imagina que entras a un festival: en la puerta enseñas tu entrada una sola vez y te ponen una **pulsera sellada** para moverte por el recinto sin tener que enseñar el DNI en cada barra. En aplicaciones modernas, esa pulsera es un **JWT (*JSON Web Token*)**: un pase digital con tus datos básicos de sesión (tu ID de usuario, rol y fecha de caducidad) que tu aplicación adjunta en cada consulta para no reenviar tu contraseña continuamente.

Aquí se combinan dos ideas del **Tema 5** que protegen frente a **dos actores distintos**:

*   **HTTPS / TLS (protege frente a terceros en la red):** cifra el túnel entre tu ordenador y Supabase para que nadie en el Wi-Fi pueda leer ni interceptar tus peticiones durante el viaje.
*   **Firma digital del JWT (protege frente al propio usuario):** el JWT se guarda en el dispositivo del cliente y su contenido **no está cifrado** (se puede leer, por eso nunca lleva contraseñas). Nada impide que un usuario curioso lo abra y cambie `"user_id": "ana"` por `"carlos"` antes de enviarlo por HTTPS. Para impedir esa falsificación, el JWT incluye una **firma digital** (hash + clave privada del servidor): por el **efecto avalancha** del hash, cambiar un solo carácter rompe la firma y Supabase rechaza la petición al instante.
*   **Caducidad (expiración):** el JWT tiene una vida útil corta (normalmente **~1 hora**) para acotar el daño si alguien lo robara; cuando caduca, la librería usa aparte un *refresh token* para renovarlo automáticamente sin pedir la contraseña otra vez.

#### Cómo encajan las credenciales de Supabase
*   **`anon` / `publishable`:** solo identifica a tu proyecto ante la puerta de entrada, pero no demuestra quién eres.
*   **`JWT`:** es tu pulsera firmada; le dice a PostgreSQL quién eres (`auth.uid()`) para que **RLS** te devuelva únicamente tus filas.
*   **`service_role` / `secret`:** es la **llave maestra** que ignora RLS y abre todas las tablas; solo puede vivir en servidores privados y **nunca** debe ir en aplicaciones cliente ni en GitHub.


