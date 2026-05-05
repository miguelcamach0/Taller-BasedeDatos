# 🏪 Sistema de Gestión de Tienda

Sistema de gestión de **Productos y Clientes** desarrollado con Python, Tkinter y MySQL.

---

## 📁 Estructura de Archivos

```
tienda_sistema/
│
├── main.py                        ← Punto de entrada principal
│
├── database/
│   ├── __init__.py
│   └── db_config.py               ← Clase GestorBaseDatos (conexión MySQL)
│
├── models/
│   ├── __init__.py
│   ├── producto.py                ← Clase Producto (CRUD + Informes)
│   └── cliente.py                 ← Clase Cliente (CRUD + Historial)
│
├── views/
│   ├── __init__.py
│   ├── vista_productos.py         ← Módulo UI de Productos
│   └── vista_clientes.py          ← Módulo UI de Clientes
│
└── utils/
    ├── __init__.py
    └── ui_helpers.py              ← Estilos y widgets reutilizables
```

---

## ⚙️ Requisitos

- Python 3.10 o superior
- XAMPP con MySQL corriendo (phpMyAdmin en localhost)
- Librería: `mysql-connector-python`

---

## 🚀 Instalación

### 1. Instala la dependencia

```bash
pip install mysql-connector-python
```

### 2. Configura la base de datos

Abre XAMPP y pon en marcha el servicio **MySQL**.

Si tu phpMyAdmin tiene contraseña, edita `database/db_config.py`:

```python
USER     = "root"
PASSWORD = ""       # ← Cambia aquí si tienes contraseña
```

La base de datos **tienda_db** y sus tablas se crean **automáticamente** al iniciar la app.

### 3. Ejecuta la aplicación

```bash
cd tienda_sistema
python main.py
```

---

## 🗄️ Tablas creadas automáticamente

| Tabla               | Descripción                             |
|---------------------|-----------------------------------------|
| `productos`         | ID, nombre, precio, stock, categoría    |
| `clientes`          | ID, nombre, apellidos, email            |
| `historial_compras` | cliente_id, monto, descripción, fecha   |

---

## 📦 Módulo Productos

| Función        | Descripción                                      |
|----------------|--------------------------------------------------|
| Nuevo          | Limpia el formulario para agregar                |
| Guardar        | Inserta o actualiza un producto                  |
| Editar         | Carga el registro seleccionado al formulario     |
| Eliminar       | Borra el producto seleccionado                   |
| Buscar         | Filtra por nombre o categoría en tiempo real     |

**Informes disponibles:**
- 💰 **Valor Total del Inventario** — suma de `precio × stock`
- 🏷️ **Valor por Categoría** — agrupado por categoría con totales
- ⚠️ **Stock Bajo** — productos con stock menor o igual a N unidades

---

## 👤 Módulo Clientes

| Función          | Descripción                                      |
|------------------|--------------------------------------------------|
| Nuevo            | Limpia el formulario                             |
| Guardar          | Inserta o actualiza un cliente                   |
| Editar           | Carga datos del cliente al formulario            |
| Eliminar         | Borra el cliente y su historial completo         |
| Agregar Compra   | Registra un monto en el historial del cliente    |
| Quitar Compra    | Elimina una compra del historial                 |

**Informes disponibles:**
- 👤 **Total por Cliente** — suma del historial de cada cliente
- 💵 **Total Global de Compras** — suma de todas las compras registradas

---

## 🧩 Clases principales

| Clase              | Archivo                      | Responsabilidad                       |
|--------------------|------------------------------|---------------------------------------|
| `GestorBaseDatos`  | `database/db_config.py`      | Conexión, queries, ciclo de vida BD   |
| `Producto`         | `models/producto.py`         | Entidad producto, CRUD, informes      |
| `Cliente`          | `models/cliente.py`          | Entidad cliente, CRUD, historial      |
| `VistaProductos`   | `views/vista_productos.py`   | Interfaz gráfica módulo productos     |
| `VistaClientes`    | `views/vista_clientes.py`    | Interfaz gráfica módulo clientes      |
| `AplicacionTienda` | `main.py`                    | Ventana raíz, orquestador             |

---

## 💡 Notas

- El sistema usa `ON DELETE CASCADE` para eliminar el historial cuando se borra un cliente.
- La búsqueda en tiempo real filtra mientras escribes.
- Las ventanas de informes se abren en ventanas secundarias con tablas propias.
