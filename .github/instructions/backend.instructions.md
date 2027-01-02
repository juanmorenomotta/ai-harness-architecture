---
applyTo: "backend/**/*.php"
---

<!-- GENERADO por scripts/generate_component_instructions.py — NO EDITAR A MANO.
     Fuente: profiles/laravel-php/laravel-php.instructions.md + .harness/components.yaml
     Para cambiarlo: edita la plantilla o el registro y ejecuta --write. -->

# Perfil laravel-php — instrucciones de codificación

Reglas de codificación para componentes Laravel 11 / PHP 8.2. Perfil del harness
(ADR-023): se referencia desde el workspace, no se copia.

`backend` es un token, no una ruta: el nombre de la carpeta lo define la instalación
(puede ser `backend`, o `services/parking` si hay varios microservicios con este mismo
perfil). Ningún perfil fija nombres de componentes.

## Patrones

- Seguir patrones Laravel 11 y Eloquent existentes en el componente.
- Autenticación con Sanctum; no introducir otro mecanismo sin spec.
- Mantener APIs y migraciones compatibles (contrato versionado, ADR-013).

## Datos y migraciones

- Agregar migraciones reversibles para todo cambio de esquema (`down()` implementado).
- MySQL como base de datos; no introducir otro motor sin ADR.

## Pruebas

- Mantener pruebas Feature para contratos API y reglas de negocio (PHPUnit 10).
- Ejecutar primero la prueba focalizada, luego la suite relacionada.
- Comandos del componente: `php artisan test --testdox`, `php artisan migrate:status`.

## Reglas transversales

- No inventar requisitos fuera de la spec vigente (`.spec/<feature>/scope.md`).
- Validar después de cada cambio sustantivo.
- Usar SVG para QR operativo; no introducir Imagick sin aprobación.
