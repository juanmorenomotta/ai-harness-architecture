# Task 002 — Perfil vue3-vite

## Objetivo

Crear `profiles/vue3-vite/` con los tres artefactos del perfil para un componente Vue 3 + Vite.

## Criterio de aceptación

- Existen `instructions.md`, `permissions.yaml`, `gate.yaml` en `profiles/vue3-vite/`.
- `instructions.md` tiene frontmatter `applyTo: "<componente>/src/**/*.{vue,js}"` y deriva
  de las reglas reales de cochera (Vue 3 Composition API, Vite, Vue Router, Pinia, Axios;
  reutilizar componentes `ui/` y tokens de `assets/styles`; tarjetas responsive como
  unidad visual; no duplicar estilos de modales/botones/badges; `npm run build`).
- `permissions.yaml` es el contenido actual de `templates/permissions/vue.yaml`.
- `gate.yaml` declara lint/format/typecheck/tests del stack (eslint, prettier, vue-tsc,
  vitest/npm test).

## Archivos

- `profiles/vue3-vite/instructions.md` (nuevo)
- `profiles/vue3-vite/permissions.yaml` (nuevo)
- `profiles/vue3-vite/gate.yaml` (nuevo)

## Commit

`sdd: task 002 - perfil vue3-vite (instructions, permissions, gate)`
