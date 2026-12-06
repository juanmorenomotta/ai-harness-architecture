# Tarea 003 — Enlazar las guías y verificar los criterios

- **Feature**: `guias-flujo-trabajo`
- **Criterios de scope**: CA-6 (completo), CA-7, CA-8, CA-9
- **Depende de**: 001, 002
- **Estimación**: S
- **Rama**: `spec/guias-flujo-trabajo` (convención declarada en design.md)

## Objetivo

Dejar las dos guías enlazadas desde los documentos de entrada del harness y verificar
todos los criterios de aceptación del scope.

## Archivos

- `README.md` (modificar: añadir enlaces a las dos guías en la sección Workspace)
- `docs/inicio-harness-sdd.md` (modificar: añadir enlaces en la cabecera de documentos)

## Criterio de aceptación

- [ ] **CA-7**: ambos documentos enlazan `docs/flujo-componentes.md` y
      `docs/flujo-mantenimiento-harness.md`.
      Verificación: `grep -n "flujo-componentes" README.md docs/inicio-harness-sdd.md` y
      `grep -n "flujo-mantenimiento-harness" README.md docs/inicio-harness-sdd.md`
- [ ] **CA-6 (completo)**: cada guía tiene ≥ 6 referencias `ADR-` distintas.
      Verificación: `grep -o "ADR-0[0-9][0-9]" docs/flujo-*.md | sort -u | wc -l`
- [ ] **CA-8**: `python scripts/validate_harness.py` termina en COHERENTE (exit 0).
      Verificación: ejecución real con el código de salida registrado
- [ ] **CA-9**: el trabajo está en la rama `spec/guias-flujo-trabajo`, con un commit por
      tarea, y la rama está subida al remoto.
      Verificación: `git log --oneline origin/main..HEAD` muestra los commits de la feature

## Evidencia para el Verifier

Salidas de los greps y de `validate_harness.py`; `git log --oneline` de la rama.

## Notas de implementación

- En `README.md`, los enlaces van en la sección «Workspace de desarrollo» (o una tabla de
  documentos si ya existe una más adecuada).
- En `docs/inicio-harness-sdd.md`, actualizar también la línea de estado si menciona el
  número de ADRs o documentos, para no dejarla más desactualizada de lo que ya está.

## Fuera de alcance de esta tarea

- Reescribir `inicio-harness-sdd.md` completo (su actualización general es deuda conocida).
- Crear el verify.md (eso lo hace el rol `sdd-verifier`, no esta tarea).
- Push final y merge (G3): lo hace el humano.
