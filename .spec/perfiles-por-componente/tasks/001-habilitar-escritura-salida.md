# Tarea 001 — Habilitar la escritura del maintainer sobre la salida de instrucciones

- **Feature**: `perfiles-por-componente`
- **Ejecutor**: `harness-maintainer` (toca `.agents/`, R4)
- **Criterios de scope**: ninguno directo (tarea de habilitación); soporta AC-7
- **Depende de**: ninguna
- **Estimación**: S
- **Rama**: `chore/generacion-instructions-componentes`

## Objetivo

Permitir que el rol `harness-maintainer` escriba en `.github/instructions/**`, la carpeta de salida
decidida en S4.1, que hoy no pertenece a ningún rol.

## Archivos

- `.agents/policies/permissions.yaml` (modificar)

## Criterio de aceptación

- [ ] **HAB-1**: `.github/instructions/**` figura en `roles.harness-maintainer.writable_paths`
      Verificación: `python -c "import sys;sys.path.insert(0,'scripts');import harness_yaml;d=harness_yaml.load('.agents/policies/permissions.yaml');print('\n'.join(d['roles']['harness-maintainer']['writable_paths']))" | Select-String '\.github/instructions/\*\*'`
- [ ] **HAB-2**: `protected_paths` sigue teniendo `AGENTS.md` y `.github/workflows/**`
      Verificación: mismo comando anterior sobre la clave `protected_paths` → las dos entradas presentes
- [ ] **HAB-3**: el validador sigue COHERENTE y con recuento ≥ base
      Verificación: `python scripts/validate_harness.py` → `COHERENTE`, exit 0, `Comprobaciones: >= 140`
- [ ] **HAB-4** (prueba negativa): añadir `AGENTS.md` a `writable_paths` hace fallar el validador
      Verificación: fixture → `python scripts/validate_harness.py` exit 1 → revertir fixture

## Evidencia para el Verifier

`git diff` de una sola línea efectiva (más el comentario) en `permissions.yaml`; salida del
validador con el recuento; la prueba negativa ejecutada y revertida (`git status` limpio).

## Notas de implementación

- La entrada va junto a `.github/agents/**` y `.github/prompts/**`, con un comentario que diga que
  es la salida del generador (ADR-024).
- No tocar `global_deny`: `.github/instructions/**` no está denegado.
- Commit con trailer `Rol: harness-maintainer`.

## Fuera de alcance de esta tarea

Crear la carpeta de salida, el registro o el generador. Aquí solo se abre el permiso.
