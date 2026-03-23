# cp_3 — Práctica de Ciberseguridad

Aplicación de gestión de biblioteca (libros y autores) construida con FastAPI y SQLite.
El propósito del proyecto es practicar principios de desarrollo seguro: Secure by Design,
menor privilegio, validación de entradas, gestión de dependencias y análisis SAST.

## Requisitos

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) como gestor de paquetes

## Instalación y puesta en marcha
```bash
# 1. Clonar el repositorio y entrar al directorio
cd cp_3

# 2. Instalar dependencias (crea .venv automáticamente)
uv sync

# 3. Copiar plantilla de variables de entorno y rellenar valores
copy .env.example .env

# 4. Generar SECRET_KEY segura
uv run python -c "import secrets; print(secrets.token_hex(32))"
# Pegar el resultado como valor de SECRET_KEY en .env

# 5. Arrancar el servidor
uv run uvicorn src.main:app --reload
```

El servidor queda disponible en `http://127.0.0.1:8000`.
Documentación interactiva en `http://127.0.0.1:8000/docs`.

## Variables de entorno

| Variable | Obligatoria | Descripción |
|---|---|---|
| `SECRET_KEY` | Sí | Clave para firmar tokens JWT. Sin ella la app no arranca. |
| `ADMIN_INITIAL_PASSWORD` | No | Password del usuario admin inicial. Si no se define, el admin no se crea. |
| `DEBUG` | No | Activar modo debug. Por defecto `False`. |

## Endpoints

| Método | Ruta | Acceso | Descripción |
|---|---|---|---|
| POST | /api/auth/login | Público | Obtener token JWT |
| GET | /api/libros/ | Público | Listar libros |
| GET | /api/libros/{id} | Público | Obtener libro por ID |
| GET | /api/libros/buscar/autor | Público | Buscar por autor |
| POST | /api/libros/ | Autenticado | Crear libro |
| DELETE | /admin/libros/{id} | Admin | Eliminar libro |
| POST | /admin/libros/exportar | Admin | Exportar reporte |

## Ejecutar herramientas de análisis
```bash
# Auditoría de dependencias
uv run pip-audit --format json -o reports/pip_audit_report.json

# Análisis estático de seguridad (SAST)
uv run bandit -r src -f json -o reports/bandit_report.json

# Linter
uv run pylint src --output-format=text > reports/pylint_report.txt
```

Los reportes se guardan en `reports/`. Los archivos `.json` y `.txt` están
excluidos del repositorio por `.gitignore` y se regeneran con estos comandos.

## Estructura del proyecto
```
src/
├── config.py         — variables de entorno y configuración
├── main.py           — entrada de la aplicación FastAPI
├── routes/           — endpoints HTTP (capa de entrada)
├── services/         — lógica del negocio
├── schemas/          — validación de datos con Pydantic
└── db/               — conexión y modelos de base de datos
docs/
├── analisis_diseño.md        — Ejercicio 1: auditoría y diseño
├── gestion_dependencias.md   — Ejercicio 4: dependencias
└── correcciones_priorizadas.md — Ejercicio 5: resumen SAST
reports/
├── bandit_report_antes.json  — SAST sobre código vulnerable
├── bandit_report_despues.json — SAST sobre código corregido
├── pylint_report_despues.txt  — linter sobre código corregido
└── pip_audit_report.json      — auditoría de dependencias
```

## Documentación de ejercicios

- [Análisis de diseño y auditoría inicial](docs/analisis_diseño.md)
- [Gestión de dependencias](docs/gestion_dependencias.md)
- [Correcciones priorizadas](docs/correcciones_priorizadas.md)