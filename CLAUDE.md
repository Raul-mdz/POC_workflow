# POC_workflow

Repositorio de pruebas para workflows de GitHub Actions (limpieza de ramas y Claude Code Review).

## Reglas de código Python

Estas reglas son obligatorias. Un cambio que las incumpla debe corregirse antes del merge.

Si un incumplimiento es intencional, se marca en la misma línea con un comentario que explique
el motivo. Si la regla tiene código de Ruff, se usa `# noqa: <código>` (por ejemplo
`# noqa: E722 - motivo`), para que la misma marca silencie al linter y al review.

### Seguridad

- Las consultas SQL siempre se ejecutan con parámetros (`?` o `:nombre`). Está prohibido
  construir SQL con f-strings, `+`, `.format()` o `%`.
  *Ref: OWASP Top 10 A03:2021 Injection · CWE-89 · Ruff S608*
- Prohibido escribir en el código contraseñas, tokens o claves. Se leen de variables de entorno
  o de un gestor de secretos.
  *Ref: CWE-798 · Ruff S105, S106, S107*
- Los secretos (contraseñas, tokens, firmas) se comparan con `hmac.compare_digest`, nunca con `==`.
  *Ref: CWE-208 · documentación de `hmac.compare_digest`*

### Recursos

- Conexiones a base de datos, archivos y sockets se cierran siempre: con `with` o con
  `try/finally`.
  *Ref: CWE-772 · Ruff SIM115*
- `with sqlite3.connect(...) as conn` NO cierra la conexión (solo hace commit o rollback).
  Para cerrarla usar `contextlib.closing(sqlite3.connect(...))` o llamar a `conn.close()`.
  *Ref: documentación de Python, módulo `sqlite3`, uso de la conexión como context manager*

### Manejo de errores

- Prohibido `except:` sin tipo. Se capturan excepciones concretas.
  *Ref: PEP 8 · CWE-396 · Ruff E722, BLE001*
- Prohibido silenciar errores: un `except` que no relanza debe registrar el error (logging)
  y dejar el estado consistente (por ejemplo, hacer `rollback()`).
  *Ref: CWE-390 · Ruff S110*

### Valores límite

- Toda función que divide por el tamaño de una colección, o accede a `[0]`, `max()` o `min()`
  sobre ella, maneja explícitamente el caso de colección vacía.
  *Ref: CWE-369*
- Antes de usar el resultado de `fetchone()`, `dict.get()` o cualquier función que puede
  devolver `None`, se comprueba que no sea `None`.
  *Ref: CWE-476*

### Números

- Prohibido comparar floats con `==` o `!=`. Usar `math.isclose`.
  *Ref: CWE-1077 · PEP 485 · tutorial de Python, "Floating-Point Arithmetic: Issues and Limitations"*
- Los importes de dinero se representan con `decimal.Decimal`, no con `float`.
  *Ref: documentación de Python, módulo `decimal`*

### Funciones

- Prohibidos los argumentos por defecto mutables (`[]`, `{}`, `set()`). Usar `None` y crear
  el objeto dentro de la función.
  *Ref: tutorial de Python, "Default Argument Values" · Ruff B006*
