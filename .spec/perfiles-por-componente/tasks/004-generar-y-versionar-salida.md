# Tarea 004 — Generar y versionar las instrucciones de los componentes

- **Feature**: `perfiles-por-componente`
- **Ejecutor**: `harness-maintainer` (toca `.github/instructions/**`, R4)
- **Criterios de scope**: AC-1, AC-2, AC-3, AC-4
- **Depende de**: 001, 003
- **Estimación**: S
- **Rama**: `chore/generacion-instructions-componentes`

## Objetivo

Producir con `--write` la salida derivada del registro y dejarla versionada en el repositorio.

## Archivos

- `.github/instructions/backend.instructions.md` (crear)
- `.github/instructions/backend-testing.instructions.md` (crear)
- `.github/instructions/frontend.instructions.md` (crear)
- `.github/instructions/frontend-testing.instructions.md` (crear)

## Criterio de aceptación

- [ ] **AC-1.1**: cada generado contiene la ruta literal de su componente en `applyTo`
      Verificación: `Select-String -Path .github/instructions/backend.instructions.md -Pattern 'applyTo: "backend/'` → 1 coincidencia; ídem `frontend` con `frontend/`
- [ ] **AC-2.1**: dos componentes del mismo perfil producen dos `applyTo` distintos
      Verificación: fixture con `backend` y `backend/database` en `laravel-php` → `--write` → existen `backend.instructions.md` y `backend-database-fixture.instructions.md` con `applyTo` distintos → revertir registro, `--write`, y confirmar `git status` limpio
- [ ] **AC-3.1**: ningún nombre de componente aparece bajo `profiles/**`
      Verificación: `git status --short -- profiles/` → sin cambios; y `grep -rn "backend/\|frontend/" profiles/` → sin coincidencias
- [ ] **AC-4.1**: dos generaciones seguidas producen bytes idénticos
      Verificación: `--write`; `Get-FileHash .github/instructions/*.md`; `--write`; `Get-FileHash` de nuevo → hashes iguales
- [ ] **AC-4.2**: una tercera ejecución con `--check` sale 0
      Verificación: `python scripts/generate_component_instructions.py --check` → exit 0
- [ ] **AC-9.1** (humano): las reglas del componente correcto se aplican y no otras
      Verificación: *Agent Debug Logs* tras editar un archivo de `backend/` → entre las instrucciones incluidas aparece `backend.instructions.md`, y no `frontend.instructions.md` (captura)

## Evidencia para el Verifier

Los cuatro archivos con su cabecera «GENERADO — NO EDITAR A MANO» y la ruta de la plantilla de
origen; los hashes de las dos generaciones; la salida 0 de `--check`; y la captura del editor.

## Notas de implementación

- No editar a mano ningún generado: si algo no cuadra, se corrige la plantilla en `profiles/` y se
  regenera. Un `git diff` del generado tras tocar solo la plantilla debe ser el esperado.
- El fixture de AC-2 usa `backend/database`, que ya existe como carpeta: **no** se crean carpetas
  fuera del harness.
- Commit con trailer `Rol: harness-maintainer`.

## Fuera de alcance de esta tarea

Cambiar `settings.json` (tarea 006), el validador (tarea 005) y la documentación (tarea 007).
