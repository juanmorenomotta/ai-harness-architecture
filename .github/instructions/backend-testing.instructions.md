---
applyTo: "backend/tests/**/*.php"
---

<!-- GENERADO por scripts/generate_component_instructions.py — NO EDITAR A MANO.
     Fuente: profiles/laravel-php/testing.instructions.md + .harness/components.yaml
     Para cambiarlo: edita la plantilla o el registro y ejecuta --write. -->

# Perfil laravel-php — pruebas

Reglas de prueba para los componentes Laravel 11 / PHP 8.2. Perfil del harness
(ADR-023): se referencia desde el workspace, no se copia. `backend` es un token:
lo resuelve la instalación, no el perfil.

Cada perfil es autosuficiente: un workspace puede tener solo este componente, así que
las reglas transversales de prueba se repiten aquí y en cada perfil, a propósito, en
lugar de depender de que exista otro.

## Patrones

- Mantener pruebas Feature para contratos API y reglas de negocio (PHPUnit 10).
- Probar contratos observables y casos negativos, no detalles de implementación.
- Mantener pruebas aisladas con `RefreshDatabase` cuando corresponda.

## Informe

- Reportar en el informe los tests, las assertions y el exit code del comando ejecutado.

## Performance

- Para performance, registrar `EXPLAIN`/`SHOW INDEX` y no agregar índices sin evidencia.
