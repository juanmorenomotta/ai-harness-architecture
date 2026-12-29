# Tarea 005 — Detectar la deriva de la salida en el validador

- **Feature**: `perfiles-por-componente`
- **Ejecutor**: `harness-maintainer` (toca `scripts/`, R4)
- **Criterios de scope**: AC-6, AC-7
- **Depende de**: 003, 004
- **Estimación**: M
- **Rama**: `chore/generacion-instructions-componentes`

## Objetivo

Añadir a `validate_harness.py` una comprobación que recalcula el plan y falla si la salida en disco
no coincide con él.

## Archivos

- `scripts/validate_harness.py` (modificar)

## Criterio de aceptación

- [ ] **AC-6.1**: editar un generado a mano hace fallar el validador
      Verificación: añadir una línea a `.github/instructions/backend.instructions.md` → `python scripts/validate_harness.py` → exit 1 con mensaje que nombra el archivo → revertir fixture
- [ ] **AC-6.2**: un generado **ausente** hace fallar el validador
      Verificación: borrar un generado → exit 1 con el archivo nombrado → `--write` para restaurar
- [ ] **AC-6.3**: un generado **sobrante** (sin entrada en el registro) hace fallar el validador
      Verificación: crear `.github/instructions/fantasma.instructions.md` → exit 1 → borrar
- [ ] **AC-7.1**: sin deriva, el validador sigue COHERENTE y suma comprobaciones
      Verificación: `python scripts/validate_harness.py` → `COHERENTE`, exit 0, `Comprobaciones` ≥ 140 + las nuevas
- [ ] **AC-7.2**: sin registro de componentes el validador **avisa**, no falla
      Verificación: fixture que renombra `.harness/components.yaml` → exit 0 con advertencia → revertir

## Evidencia para el Verifier

Los tres fixtures de deriva con su exit code y mensaje; el recuento antes/después; y la advertencia
no bloqueante del caso sin registro.

## Notas de implementación

- Importar el generador desde `scripts/` con el mismo `sys.path.insert` que ya usa el módulo para
  `harness_yaml`.
- La comprobación **no escribe**: usa `plan_outputs` y compara.
- Cada caso hace `report.tick()`, para que AC-7 («mismo número o más») sea medible.
- Registrar la función en `validate()` junto al resto de checks.
- Commit con trailer `Rol: harness-maintainer`.

## Fuera de alcance de esta tarea

Cambiar el generador (si un caso no se puede comprobar, se reformula esta tarea y se bloquea, no se
parchea el generador para que pase el check).
