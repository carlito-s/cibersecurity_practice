# Gestión de dependencias y escaneo

## 1. Archivo de dependencias reproducible

Este proyecto usa `uv` como gestor de paquetes. El archivo `uv.lock` generado
automáticamente por `uv sync` es el lockfile — fija las versiones exactas de
todas las dependencias directas y transitivas, garantizando builds reproducibles
en cualquier máquina.

Para reproducir el entorno desde cero:
```bash
uv sync
```

Las dependencias de producción y desarrollo están separadas en `pyproject.toml`:

- `[project.dependencies]` — lo que necesita la app para correr
- `[dependency-groups.dev]` — herramientas solo para desarrollo (pylint, bandit, pip-audit)

Esta separación implementa el principio de menor privilegio a nivel de dependencias:
el entorno de producción no instala herramientas de análisis innecesarias.

## 2. Escaneo de vulnerabilidades

Herramienta utilizada: `pip-audit`

Comando ejecutado:
```bash
uv run pip-audit --format json -o reports/pip_audit_report.json
```

Resultado: **0 vulnerabilidades conocidas encontradas** en las dependencias
actuales. El reporte completo está en `reports/pip_audit_report.json`.

Esto no significa que el proyecto sea invulnerable — significa que ninguna
dependencia tiene un CVE registrado en la base de datos de PyPA en este momento.
Las vulnerabilidades se descubren continuamente, de ahí la necesidad de la
política de actualización definida abajo.

## 3. Política de actualización de dependencias

| Tipo de actualización | Frecuencia | Proceso |
|---|---|---|
| Parches de seguridad (CVE crítico) | Inmediata al detectarse | Actualizar, correr tests, desplegar |
| Parches menores (bugfix) | Semanal | Actualizar, correr tests, desplegar |
| Versiones menores (nuevas features) | Mensual | Actualizar, revisar changelog, correr tests |
| Versiones mayores (breaking changes) | Planificado por sprint | Rama dedicada, tests exhaustivos, revisión manual |

### Proceso de actualización

1. Correr `uv run pip-audit` para identificar CVEs
2. Actualizar la dependencia: `uv add paquete>=nueva_version`
3. Correr los tests: `uv run pytest`
4. Si los tests pasan → commit y despliegue
5. Si los tests fallan → abrir issue, aplicar compensating control mientras se resuelve

### Plan de rollback

Si una actualización rompe el entorno de producción:

1. Revertir el commit del `pyproject.toml` y `uv.lock`
2. Correr `uv sync` para restaurar versiones anteriores
3. El `uv.lock` versionado en Git garantiza que el rollback es exacto y reproducible