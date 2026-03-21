# Ejercicio 1 — Auditoría inicial y análisis de diseño

## 1. Diagrama de componentes
```
┌─────────────────────────────────────────────────────┐
│                   Cliente (HTTP)                    │
└──────────────────────┬──────────────────────────────┘
                       │ HTTP requests
┌──────────────────────▼──────────────────────────────┐
│                  FastAPI (src/)                     │
│                                                     │
│  ┌─────────────────┐    ┌─────────────────────────┐ │
│  │  routes/auth.py │    │    routes/libros.py     │ │
│  │  POST /api/auth │    │  GET  /api/libros/      │ │
│  │  /login         │    │  GET  /api/libros/{id}  │ │
│  └────────┬────────┘    │  GET  /buscar/autor     │ │
│           │             │  POST /api/libros/      │ │
│           │             │  DELETE /api/libros/{id}│ │
│           │             │  POST /exportar         │ │
│           │             └────────────┬────────────┘ │
│           │                          │              │
│  ┌────────▼──────────────────────────▼────────────┐ │
│  │              services/                         │ │
│  │   auth_service.py     libro_service.py         │ │
│  └────────────────────────┬───────────────────────┘ │
│                           │                         │
│  ┌────────────────────────▼───────────────────────┐ │
│  │                   db/                          │ │
│  │        database.py        models.py            │ │
│  └───────────────────────┬────────────────────────┘ │
└──────────────────────────┬──────────────────────────┘
                           │ sqlite3
┌──────────────────────────▼──────────────────────────┐
│               biblioteca.db (SQLite)                │
│         tablas: libros, usuarios                    │
└─────────────────────────────────────────────────────┘
```

## 2. Inventario de endpoints y privilegios

| Método | Ruta                    | Acceso      | Descripción                        |
|--------|-------------------------|-------------|------------------------------------|
| POST   | /api/auth/login         | Público     | Obtener token JWT                  |
| GET    | /api/libros/            | Público     | Listar todos los libros            |
| GET    | /api/libros/{id}        | Público     | Obtener un libro por ID            |
| GET    | /api/libros/buscar/autor| Público     | Buscar libros por autor            |
| POST   | /api/libros/            | Autenticado | Crear un libro                     |
| DELETE | /api/libros/{id}        | Admin       | Eliminar un libro                  |
| POST   | /api/libros/exportar    | Admin       | Exportar reporte (shell externo)   |

## 3. Tres violaciones de Secure by Design

### Violación 1 — Secret key con fallback hardcodeado (`config.py`, línea 3)

**Código problemático:**
```python
SECRET_KEY = os.environ.get("SECRET_KEY", "clave_secreta_123")
```

**Riesgo:** Si la variable de entorno `SECRET_KEY` no está definida, la aplicación
arranca silenciosamente con la clave `"clave_secreta_123"`. Esta clave es conocida
porque está en el código fuente del repositorio. Un atacante puede usarla para
firmar sus propios tokens JWT válidos y suplantar cualquier usuario, incluyendo admin.

**Vector de ataque:** El atacante lee el código fuente (repositorio público o filtrado),
extrae `"clave_secreta_123"`, genera un JWT con rol `"admin"` firmado con esa clave,
y llama a cualquier endpoint protegido con privilegios totales.

**Violación del principio:** Fail-safe defaults — el sistema debería fallar y negarse
a arrancar si no tiene configuración segura, no arrancar con valores inseguros por defecto.

**Corrección propuesta:** Eliminar el valor por defecto. Si `SECRET_KEY` no está en
el entorno, lanzar un error en startup que impida arrancar la aplicación.

---

### Violación 2 — Endpoint admin mezclado con superficie pública (`routes/libros.py`)

**Código problemático:**
```python
# En el mismo router, mismo prefijo /api/libros:
@router.get("/")           # público
@router.get("/buscar/autor")  # público, sin validación
@router.post("/exportar")  # admin — llama a subprocess con shell=True
```

**Riesgo:** Todos los endpoints comparten el mismo prefijo `/api/libros` y el mismo
router. No hay separación de superficie de ataque. El endpoint `/exportar` que ejecuta
comandos de shell está expuesto en el mismo espacio que los endpoints de lectura pública.
Un error de configuración en un proxy o firewall podría exponer la funcionalidad admin
sin autenticación.

**Vector de ataque:** Si en algún momento se elimina o falla el `Depends(require_admin)`
de `/exportar`, el endpoint queda completamente expuesto. Al estar en la misma superficie
que endpoints públicos, no hay ninguna capa adicional de defensa.

**Violación del principio:** Minimizar superficie de ataque y Defense in depth — los
endpoints de administración deberían vivir en un router separado con controles propios,
idealmente en un prefijo distinto como `/admin/`.

**Corrección propuesta:** Crear un `router_admin` con prefijo `/admin` y dependencias
aplicadas a nivel de router, no de endpoint individual.

---

### Violación 3 — Contraseña admin hardcodeada en el código fuente (`db/models.py`, línea 18)

**Código problemático:**
```python
ADMIN_DEFAULT_PASSWORD = "admin1234"
```

**Riesgo:** La contraseña inicial del usuario administrador está en el código fuente.
Cualquier persona con acceso al repositorio conoce las credenciales del admin. Aunque
se hashea antes de guardarse en la BD, el valor original es conocido y permite login
inmediato si no se cambia.

**Vector de ataque:** El atacante lee el repositorio, obtiene `"admin1234"`, hace POST
a `/api/auth/login` con `{"username": "admin", "password": "admin1234"}` y obtiene
un token JWT con rol admin sin necesidad de explotar ninguna vulnerabilidad técnica.

**Violación del principio:** Least Privilege y Secure by Design — las credenciales
nunca deben estar en el código. El sistema debería exigir que el admin defina su
contraseña en la primera ejecución, o leerla de una variable de entorno.

**Corrección propuesta:** Mover `ADMIN_DEFAULT_PASSWORD` a una variable de entorno
`ADMIN_INITIAL_PASSWORD`. Si no está definida, no crear el usuario admin automáticamente
y registrar un warning en los logs.

---

## 4. Backlog técnico priorizado

| Prioridad | Cambio                                              | Coste estimado | Criterio de aceptación                                      |
|-----------|-----------------------------------------------------|----------------|-------------------------------------------------------------|
| P1        | Eliminar fallback de SECRET_KEY                     | 30 min         | App no arranca si SECRET_KEY no está en entorno             |
| P1        | Mover ADMIN_DEFAULT_PASSWORD a variable de entorno  | 30 min         | No hay credenciales en el código fuente                     |
| P2        | Separar router admin en prefijo /admin/             | 1 hora         | Endpoints admin inaccesibles desde superficie pública       |
| P2        | Corregir SQL Injection en buscar_por_autor          | 20 min         | Bandit B608 no aparece en reporte post-corrección           |
| P3        | Eliminar subprocess con shell=True en exportar      | 45 min         | Bandit B602 no aparece en reporte post-corrección           |
| P3        | Añadir validación de longitud en buscar/autor       | 20 min         | Request con autor > 100 chars devuelve 422                  |