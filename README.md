# Mueblería – Sistema de Ventas (Trabajo Integrador)

Aplicación de escritorio (Tkinter / CustomTkinter) + API REST (FastAPI) con persistencia relacional en SQLite.
Arquitectura **MVC** en el backend y diseño **modular** en el frontend.

## Requisitos
- Python 3.10 o superior
- Tkinter (viene con Python en Windows/macOS; en Linux: `sudo apt install python3-tk`)

## Instalación

```bash
# 1. Crear y activar el entorno virtual
python -m venv venv

# Windows
venv\Scripts\activate
# Linux / macOS
source venv/bin/activate

# 2. Instalar dependencias
pip install -r requirements.txt
```

## Configuración (opcional)
| Variable   | Por defecto             | Descripción                        |
|------------|-------------------------|------------------------------------|
| `DB_PATH`  | `./tienda.db`           | Ubicación del archivo SQLite       |
| `API_URL`  | `http://127.0.0.1:8000` | URL de la API que consume la GUI   |

La base de datos y los datos de ejemplo (clientes y productos) se crean solos al primer arranque.

## Cómo ejecutar
Se necesitan **dos terminales** (ambas con el entorno virtual activado, en la raíz del proyecto):

**1) Servidor API**
```bash
python main.py
# equivalente: uvicorn main:app --reload
```
Documentación interactiva (Swagger): http://127.0.0.1:8000/docs

**2) Interfaz gráfica**
```bash
python run_gui.py
```

## Estructura
```
proyecto_tp/
├── app/                  # Backend (MVC)
│   ├── controllers/      # Reglas de negocio y transacciones
│   ├── models/           # Acceso a datos (SQL con parámetros ?)
│   ├── routes/           # Endpoints FastAPI
│   ├── views/            # Schemas de validación Pydantic
│   └── database.py       # Conexión SQLite, esquema y seed
├── frontend/             # Frontend de escritorio
│   ├── components/       # cards.py, forms.py, sidebar.py
│   ├── services/         # Consumo de la API (requests)
│   ├── views/            # Pantallas (Pauta Desafío en sales_view.py)
│   ├── config.py
│   └── app.py            # MainWindow y orquestador
├── main.py               # Servidor Uvicorn
├── run_gui.py            # Launcher de la GUI
└── requirements.txt
```

## Modelo de datos (4 tablas)
`customers` ← `sales` → `sale_details` → `products`
- `PRAGMA foreign_keys = ON` en cada conexión, `row_factory = sqlite3.Row`.
- `CHECK` en stock/precio/cantidad; `UNIQUE` en email y DNI.

## Endpoints
| Método | Ruta                                   | Descripción                                   | Códigos          |
|--------|----------------------------------------|-----------------------------------------------|------------------|
| GET    | `/customers/search?email=` o `?dni=`   | **Req. A** – búsqueda exacta de cliente       | 200, 400, 404    |
| GET    | `/customers`, `/customers/{id}`        | Listado / detalle                             | 200, 404         |
| POST   | `/customers`                           | Alta de cliente                               | 201, 400, 422    |
| GET    | `/products/search?name=`               | **Req. B** – `LIKE %nombre%`                  | 200, 400, 404    |
| GET    | `/products`, `/products/{id}`          | Listado / detalle (stock en tiempo real)      | 200, 404         |
| POST   | `/products`                            | Alta de producto                              | 201, 422         |
| POST   | `/sales`                               | Registrar venta (transacción ACID)            | 201, 400, 404    |
| GET    | `/sales`, `/sales/{id}`                | Historial / detalle                           | 200, 404         |

## Reglas de negocio
- Un cliente **inactivo** no puede comprar.
- Los renglones repetidos del mismo producto se unifican.
- No se vende más que el stock disponible.
- Precio unitario y subtotal se congelan en el detalle al momento de la venta.

## Atomicidad
`POST /sales` ejecuta en una sola transacción (`BEGIN IMMEDIATE` … `commit`): validar cliente → validar y descontar stock
(`UPDATE ... WHERE stock >= ?`) → insertar cabecera → insertar detalle. Ante cualquier error se hace `conn.rollback()`,
por lo que no queda stock descontado sin venta ni ventas sin detalle.

## Pauta Desafío
- **Req. A** (`frontend/views/sales_view.py`): Entry + botón *Buscar* (y Enter) por email o DNI → fija y muestra
  `✓ Cliente: #id nombre (dni)`; si no existe, advierte sin romper la app.
- **Req. B**: Entry + *Buscar* con coincidencia parcial. Un resultado → se fija automáticamente; varios → listado para
  elegir. Muestra ID, precio y stock actual antes de habilitar la cantidad y el botón *Agregar al carrito*.

## Datos de ejemplo
Clientes: `meli@meli.com` (DNI 543354124), `juan@mail.com`, `ana@mail.com`, `carlos@mail.com` (inactivo).
Productos: silla, mesa, armario, mesa de noche, sillón (sin stock).
