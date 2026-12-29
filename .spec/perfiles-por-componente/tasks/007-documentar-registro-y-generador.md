# Tarea 007 — Documentar el registro, el generador y el cierre del pendiente 17

- **Feature**: `perfiles-por-componente`
- **Ejecutor**: `sdd-developer` (toca `docs/` y `README.md`, no es maquinaria)
- **Criterios de scope**: AC-10 (soporte), AC-1 (documentación del flujo)
- **Depende de**: 006
- **Estimación**: S
- **Rama**: `task/perfiles-por-componente/007`

## Objetivo

Actualizar la documentación del harness para describir el flujo de activación por componente y
cerrar el pendiente 17.

## Archivos

- `README.md` (modificar: sección «Perfiles de tecnología»)
- `docs/pendientes.md` (modificar: fila 17 y su detalle)

## Criterio de aceptación

- [ ] **AC-1.1**: el README explica el flujo en dos acciones
      Verificación: la sección contiene la entrada en `.harness/components.yaml`, el comando `--write` y el comando `--check`
- [ ] **AC-10.1**: el README enlaza ADR-024 y el generador
      Verificación: `Select-String -Path README.md -Pattern '024-|generate_component_instructions'` → ≥ 2 coincidencias
- [ ] **AC-10.2**: el pendiente 17 figura como HECHO con su causa raíz
      Verificación: `Select-String -Path docs/pendientes.md -Pattern '17'` → la fila indica HECHO y menciona que el token no casaba con ningún archivo
- [ ] **AC-10.3**: el README ya no describe el placeholder `<componente>` como algo que el editor resuelve
      Verificación: la sección de perfiles no afirma que `applyTo` con token se aplique directamente

## Evidencia para el Verifier

El diff de las dos secciones; la búsqueda de las coincidencias; y que el único archivo tocado fuera
de `docs/` y `README.md` no existe (`git diff --stat`).

## Notas de implementación

- Escribir para alguien que añade su **segundo** componente del mismo stack: ese es el caso que
  justifica todo el diseño.
- Documentar que los generados se versionan y no se editan a mano.
- No reescribir el histórico del pendiente 17: añadir el estado y la causa, conservando lo previo.
- Commit `docs: ...` con trailer `Rol: sdd-developer`.

## Fuera de alcance de esta tarea

Tocar `profiles/`, `scripts/`, `templates/`, `.harness/` o `.agents/`: todo eso ya lo hicieron las
tareas 001–006.
