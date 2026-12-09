# POC_workflow

Escenario de pruebas para la eliminación automática de ramas JIRA obsoletas con GitHub Actions.

## Workflow: `🧹 JIRA Branch Cleanup`

Archivo: [`.github/workflows/manual.yml`](.github/workflows/manual.yml)

### Cuándo se ejecuta

| Disparador | Días de antigüedad | Modo |
|---|---|---|
| Programado (días 1, 11 y 21 de cada mes, 02:00 UTC) | 10 | **Elimina de verdad** |
| Manual (`workflow_dispatch`) | `days_old` (por defecto 10) | `dry_run` (por defecto **activado**) |

### Qué ramas elimina

Una rama remota se elimina solo si cumple **todo** lo siguiente:

1. Su nombre empieza con formato JIRA: `PROYECTO-123` (regex `^[A-Z]+-[0-9]+`).
   Las ramas con prefijo (`feature/ABC-123`) no se tocan.
2. No está en la lista de ramas protegidas (`main`, `master`, `dev`, `develop`, `test`, …).
3. No tiene ningún PR **abierto** con esa rama como origen.
4. Su último commit es anterior a `days_old` días.

> ⚠️ El criterio es la fecha del **último commit**, no la de creación de la rama.
> Una rama recién creada a partir de un commit antiguo, sin commits nuevos, se considera obsoleta.

### Ejecutar manualmente

```bash
# Simulación (no elimina nada)
gh workflow run manual.yml -f days_old=10 -f dry_run=true

# Eliminación real
gh workflow run manual.yml -f days_old=10 -f dry_run=false
```

El resultado (ramas eliminadas o candidatas, conservadas y errores) aparece en el **Summary** de la ejecución.
Si alguna rama no se puede eliminar (por ejemplo, por reglas de protección), el job termina en rojo.
