---
applyTo: "frontend/src/**/*.{vue,js}"
---

<!-- GENERADO por scripts/generate_component_instructions.py — NO EDITAR A MANO.
     Fuente: profiles/vue3-vite/vue3-vite.instructions.md + .harness/components.yaml
     Para cambiarlo: edita la plantilla o el registro y ejecuta --write. -->

# Perfil vue3-vite — instrucciones de codificación

Reglas de codificación para componentes Vue 3 + Vite. Perfil del harness (ADR-023):
se referencia desde el workspace, no se copia.

`frontend` es un token, no una ruta: el nombre de la carpeta lo define la instalación
(puede ser `frontend`, o cualquier otra carpeta). Ningún perfil fija nombres de
componentes.

## Patrones

- Usar Vue 3 Composition API.
- Stack: Vite, Vue Router, Pinia, Axios. No introducir otro state manager ni cliente
  HTTP sin spec.

## Estilos y componentes

- Reutilizar componentes de `src/components/ui` y tokens de `src/assets/styles`.
- Las tarjetas son la unidad visual estándar en todos los viewports: todo registro
  debe poder presentarse como tarjeta responsive.
- No crear nuevos estilos duplicados para modales, botones, badges o fechas.

## Validación

- Comando del componente: `npm run build` tras cambios sustantivos.

## Reglas transversales

- No inventar requisitos fuera de la spec vigente (`.spec/<feature>/scope.md`).
- El frontend muestra la respuesta del backend según el contrato versionado (ADR-013);
  no asumir campos no declarados en el contrato.
