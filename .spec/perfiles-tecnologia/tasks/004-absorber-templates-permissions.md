# Task 004 — Absorber templates/permissions y actualizar referencias

## Objetivo

Eliminar `templates/permissions/` (su contenido vive ahora en los perfiles) y actualizar
todas las referencias.

## Criterio de aceptación

- `templates/permissions/` ya no existe.
- `grep -r "templates/permissions"` no produce resultados en el harness (código ni docs).
- `README.md`: sección nueva «Perfiles de tecnología» que documenta estructura, cómo se
  aplica un perfil (manual, vía settings.json + PR de permisos) y cómo se crea uno nuevo
  (ejemplo guiado: fastapi-python); la sección «Agregar un componente nuevo» apunta a
  `profiles/`.
- `scripts/instantiate_harness.py`: el mensaje final menciona `profiles/` en lugar de
  `templates/permissions/`.
- `python scripts/validate_harness.py` → COHERENTE (exit 0).

## Archivos

- `templates/permissions/laravel.yaml` (eliminado)
- `templates/permissions/vue.yaml` (eliminado)
- `README.md` (editado)
- `scripts/instantiate_harness.py` (editado: solo el mensaje final)

## Commit

`sdd: task 004 - absorber templates/permissions en profiles y actualizar referencias`
