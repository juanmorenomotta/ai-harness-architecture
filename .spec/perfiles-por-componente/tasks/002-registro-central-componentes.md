# Tarea 002 — Crear el registro central de componentes

- **Feature**: `perfiles-por-componente`
- **Ejecutor**: `harness-maintainer` (toca `.harness/`, R4)
- **Criterios de scope**: ninguno directo (tarea de habilitación); aporta el insumo de AC-1 y AC-2
- **Depende de**: ninguna
- **Estimación**: S
- **Rama**: `chore/generacion-instructions-componentes`

## Objetivo

Declarar en `.harness/components.yaml` qué componentes existen, en qué carpeta y con qué perfil.

## Archivos

- `.harness/components.yaml` (crear)

## Criterio de aceptación

- [ ] **REG-1**: el archivo existe y es YAML parseable con el parser del harness
      Verificación: `python -c "import sys;sys.path.insert(0,'scripts');import harness_yaml;print(harness_yaml.load('.harness/components.yaml')['version'])"` → imprime la versión, exit 0
- [ ] **REG-2**: declara los dos componentes reales del workspace
      Verificación: el YAML contiene `name: backend` → `path: backend` → `profile: laravel-php`; y `name: frontend` → `path: frontend` → `profile: vue3-vite`
- [ ] **REG-3**: `profiles/**` no cambia
      Verificación: `git status --short -- profiles/` → sin cambios
- [ ] **REG-4**: el validador sigue COHERENTE
      Verificación: `python scripts/validate_harness.py` → exit 0, `COHERENTE`

## Evidencia para el Verifier

El archivo con su cabecera de contrato (versión, quién lo consume, que está versionado); la salida
del parseo; y `git diff --stat` mostrando únicamente ese archivo.

## Notas de implementación

- Copiar el esquema y los comentarios de `design.md` §3.1 tal cual: el archivo debe ser
  autoexplicativo para quien añada un componente en el futuro.
- Rutas **relativas a la raíz del workspace**, con `/` siempre, sin `..`.
- Commit con trailer `Rol: harness-maintainer`.

## Fuera de alcance de esta tarea

Validar el registro (eso es del generador, tarea 003) y generar salida alguna.
