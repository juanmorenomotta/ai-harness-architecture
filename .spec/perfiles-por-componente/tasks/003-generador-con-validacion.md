# Tarea 003 — Implementar el generador con validación del registro

- **Feature**: `perfiles-por-componente`
- **Ejecutor**: `harness-maintainer` (toca `scripts/`, R4)
- **Criterios de scope**: AC-5, AC-1 (renderizado)
- **Depende de**: 002
- **Estimación**: M
- **Rama**: `chore/generacion-instructions-componentes`

## Objetivo

Crear `scripts/generate_component_instructions.py`, que valida el registro, resuelve el token
`<componente>` y planifica la salida sin escribir por defecto.

## Archivos

- `scripts/generate_component_instructions.py` (crear)

## Criterio de aceptación

- [ ] **AC-5.1**: un `name` duplicado hace fallar el generador nombrando al componente
      Verificación: fixture con dos entradas `name: backend` → `python scripts/generate_component_instructions.py --check` → exit 1 y la salida contiene `'backend'` y `duplicado`
- [ ] **AC-5.2**: un `path` duplicado falla igual
      Verificación: fixture con dos entradas con `path: backend` → exit 1, mensaje con `duplicado`
- [ ] **AC-5.3**: un `path` inexistente falla nombrando el componente y la ruta
      Verificación: fixture con `path: no-existe` → exit 1, mensaje contiene `'no-existe'`
- [ ] **AC-5.4**: un `profile` inexistente falla nombrando el componente
      Verificación: fixture con `profile: stack-fantasma` → exit 1, mensaje contiene `stack-fantasma`
- [ ] **AC-5.5**: un `path` absoluto o con `..` se rechaza
      Verificación: fixtures `path: C:/tmp` y `path: ../fuera` → exit 1 en ambos
- [ ] **AC-1.1**: el renderizado sustituye **todas** las apariciones, y un token residual falla
      Verificación: plantilla de fixture con `<componente>` en frontmatter y cuerpo → el plan no contiene `<componente>`; plantilla con el token malformado → exit 1
- [ ] **GEN-1**: sin `--write`, el árbol no cambia
      Verificación: `git status --short` antes y después de ejecutar el generador sin flags → idéntico
- [ ] **AC-5.6**: sin `.harness/components.yaml`, exit 2 (bloqueo) con mensaje accionable
      Verificación: fixture que renombra el registro → exit 2 → revertir

## Evidencia para el Verifier

Los seis fixtures ejecutados con su `exit code` y el mensaje literal; la ejecución sin flags con
`git status` limpio; y el listado de funciones puras del módulo (`load_registry`,
`validate_registry`, `render_instructions`, `plan_outputs`, `diff_outputs`, `write_outputs`).

## Notas de implementación

- **`--check` por defecto; `--write` explícito.** Es la mitigación R1: la salida es una ruta fija
  (`.github/instructions/`), sin parámetro que la desplace.
- Determinismo: orden por `(name, filename)`, LF explícito (`newline=""`), UTF-8 sin BOM, cabecera
  sin fecha.
- Reutilizar `scripts/harness_yaml.py` para leer el registro, como hace el validador.
- Reutilizar el estilo de salida de `sync-adapters.sh`: `ok`/`fail`/`info`, exit codes 0/1/2.
- Códigos de salida de `design.md` §3.2. Mensajes en español, identificadores en inglés (§2.1).
- Commit con trailer `Rol: harness-maintainer`.

## Fuera de alcance de esta tarea

Escribir la salida real (tarea 004), tocar el validador (tarea 005) y modificar plantillas.
