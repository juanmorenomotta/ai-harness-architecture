---
applyTo: "frontend/src/**/*.{spec,test}.{js,ts}, frontend/tests/**/*.{js,ts}"
---

<!-- GENERADO por scripts/generate_component_instructions.py — NO EDITAR A MANO.
     Fuente: profiles/vue3-vite/testing.instructions.md + .harness/components.yaml
     Para cambiarlo: edita la plantilla o el registro y ejecuta --write. -->

# Perfil vue3-vite — pruebas

Reglas de prueba para los componentes Vue 3 + Vite. Perfil del harness (ADR-023):
se referencia desde el workspace, no se copia. `frontend` es un token: lo resuelve
la instalación, no el perfil.

Cada perfil es autosuficiente: un workspace puede tener solo este componente, así que
las reglas transversales de prueba se repiten aquí y en cada perfil, a propósito, en
lugar de depender de que exista otro.

## Patrones

- Probar contratos observables y casos negativos, no detalles de implementación.
- Consumir el contrato versionado del backend (ADR-013): no asumir campos que
  `api/openapi.yaml` no declare.
- Reportar en el informe los tests, las assertions y el exit code del comando ejecutado.

## Runner

- El componente **no tiene runner de pruebas todavía**: `package.json` solo declara
  `dev`, `build` y `preview`, y el `gate.yaml` del perfil reporta `tests` como `SKIP`.
- No introducir `vitest` (ni otro runner) sin una PR humana que agregue la
  devDependency y el script `test`; mientras falte, el gate debe seguir diciendo
  `SKIP`, nunca `PASS`.
