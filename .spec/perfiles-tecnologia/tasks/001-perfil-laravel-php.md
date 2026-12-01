# Task 001 — Perfil laravel-php

## Objetivo

Crear `profiles/laravel-php/` con los tres artefactos del perfil para un componente Laravel.

## Criterio de aceptación

- Existen `instructions.md`, `permissions.yaml`, `gate.yaml` en `profiles/laravel-php/`.
- `instructions.md` tiene frontmatter `applyTo: "<componente>/**/*.php"` y deriva de las
  reglas reales de cochera (Laravel 11, PHP 8.2, Eloquent, Sanctum; migraciones
  reversibles; Feature tests para contratos API; pruebas focalizadas primero;
  `php artisan test --testdox`).
- `permissions.yaml` es el contenido actual de `templates/permissions/laravel.yaml`.
- `gate.yaml` declara lint/format/typecheck/tests del stack con la nota de XAMPP
  (`vendor/bin/phpunit`, no el global).

## Archivos

- `profiles/laravel-php/instructions.md` (nuevo)
- `profiles/laravel-php/permissions.yaml` (nuevo)
- `profiles/laravel-php/gate.yaml` (nuevo)

## Commit

`sdd: task 001 - perfil laravel-php (instructions, permissions, gate)`
