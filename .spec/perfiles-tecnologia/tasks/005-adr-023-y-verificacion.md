# Task 005 — ADR-023 y verificación de criterios de aceptación

## Objetivo

Registrar la decisión en ADR-023 y verificar todos los criterios del scope.

## Criterio de aceptación

- `.spec/_harness/ADR/023-perfiles-de-tecnologia-referenciados.md` existe con: contexto,
  decisión (perfiles como datos opt-in, referenciados no copiados, absorción de
  templates/permissions), alternativas consideradas (copiar instructions al componente —
  descartada por duplicación que diverge), consecuencias y verificación.
- Entrada 023 en `.spec/_harness/ADR/README.md`.
- CA-1..CA-8 del scope verificados y registrados:
  - `Test-Path` de los 6 artefactos de perfiles.
  - `grep -r "templates/permissions"` sin resultados.
  - `grep -iE "laravel|vue|fastapi|php" AGENTS.md .agents/agents/` sin resultados
    (agnosticismo, CA-8).
  - `python scripts/validate_harness.py` → COHERENTE.

## Archivos

- `.spec/_harness/ADR/023-perfiles-de-tecnologia-referenciados.md` (nuevo)
- `.spec/_harness/ADR/README.md` (editado)

## Commit

`sdd: task 005 - ADR-023 perfiles de tecnologia + verificacion de criterios`
