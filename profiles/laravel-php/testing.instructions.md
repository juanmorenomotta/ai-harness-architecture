---
applyTo: "backend/tests/**/*.php"
---

# Perfil laravel-php — pruebas

Reglas de prueba para los componentes Laravel 11 / PHP 8.2. Perfil del harness
(ADR-023): se referencia desde el workspace, no se copia.

## Patrones

- Mantener pruebas Feature para contratos API y reglas de negocio (PHPUnit 10).
- Mantener pruebas aisladas con `RefreshDatabase` cuando corresponda.

## Performance

- Para performance, registrar `EXPLAIN`/`SHOW INDEX` y no agregar índices sin evidencia.
