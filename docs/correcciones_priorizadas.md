# Correcciones priorizadas — resumen ejecutivo

## Tres correcciones aplicadas por impacto y viabilidad

### 1. Remote Code Execution via subprocess shell=True (CRÍTICO)

**Hallazgo:** Bandit B602, severidad HIGH, `services/libro_service.py` línea 44.

**Problema:** `subprocess.run("echo ... " + formato, shell=True)` pasa el input
del usuario directamente al shell del sistema operativo. Un atacante con rol admin
puede enviar `formato = "x; rm -rf /"` y ejecutar comandos arbitrarios en el servidor.

**¿Falso positivo?** No. El input `formato` viene de un query parameter HTTP
controlado por el cliente. La explotación es directa.

**Corrección aplicada:** Reemplazar string por lista de argumentos con `shell=False`:
```python
subprocess.run(["echo", "Exportando reporte en formato", formato], shell=False, check=True)
```
Con `shell=False` el OS nunca interpreta el string como comando — `formato` es
tratado como dato, no como instrucción.

**Verificación:** Bandit B602 ausente en `bandit_report_despues.json`. ✓

---

### 2. SQL Injection en búsqueda por autor (ALTO)

**Hallazgo:** Bandit B608, severidad MEDIUM, `services/libro_service.py` línea 38.

**Problema:** Concatenación directa de input de usuario en query SQL:
```python
query = f"SELECT ... WHERE autor = '{autor}'"
```
Un atacante puede enviar `autor = "' OR '1'='1"` para obtener todos los registros,
o `"'; DROP TABLE libros; --"` para destruir datos. El endpoint `/buscar/autor`
es público — no requiere autenticación.

**¿Falso positivo?** No. La función recibe un string del usuario y lo concatena
sin ningún tratamiento.

**Corrección aplicada:** Consulta parametrizada con placeholder `?`:
```python
conn.execute("SELECT ... WHERE autor = ?", (autor,))
```
El driver SQLite trata el parámetro como dato puro, nunca como SQL.

**Verificación:** Bandit B608 ausente en `bandit_report_despues.json`. ✓

---

### 3. Contraseña hardcodeada en código fuente (ALTO)

**Hallazgo:** Bandit B105, severidad LOW, `db/models.py` línea 19.

**Problema:** `ADMIN_DEFAULT_PASSWORD = "admin1234"` en el código fuente. Cualquier
persona con acceso al repositorio conoce la contraseña del administrador y puede
autenticarse sin explotar ninguna vulnerabilidad técnica.

**¿Falso positivo?** No. La constante se usa directamente para crear el usuario
admin en la base de datos durante la inicialización.

**Corrección aplicada:** Mover la contraseña a variable de entorno `ADMIN_INITIAL_PASSWORD`.
Si no está definida, el usuario admin no se crea y se emite un WARNING en consola.
Ninguna credencial queda en el código fuente.

**Verificación:** Bandit B105 ausente en `bandit_report_despues.json`. ✓

---

## Plan de seguimiento

| Hallazgo restante | Tipo | Acción |
|---|---|---|
| B404 import subprocess | Informativo | Aceptar — el uso es necesario y controlado |
| B607 partial path `echo` | Falso positivo | Aceptar — `echo` es builtin del shell, no un ejecutable externo |
| B603 subprocess sin shell | Falso positivo | Aceptar — es exactamente la forma segura recomendada por Bandit |
| Pylint C0114/C0116 docstrings | Estilo | Añadir docstrings en siguiente iteración de desarrollo |
| Pylint W0707 raise-missing-from | Robustez | Corregir en siguiente iteración para mejor trazabilidad de errores |