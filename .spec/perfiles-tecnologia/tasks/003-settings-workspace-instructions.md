# Task 003 — settings.json del workspace con instructions referenciadas

## Objetivo

Actualizar `templates/workspace/.vscode/settings.json` para que el workspace referencie
los perfiles como ubicaciones de instructions (D1: referenciadas, no copiadas).

## Criterio de aceptación

- El JSON sigue siendo parseable.
- Contiene `chat.instructionsFilesLocations` con las carpetas
  `ai-harness-architecture/profiles/laravel-php` y
  `ai-harness-architecture/profiles/vue3-vite` en `true`.
- Se mantiene intacta la configuración existente (`chat.agentFilesLocations`,
  `chat.promptFilesLocations`).
- Comentario actualizado explicando que las instructions se referencian, no se copian.

## Archivos

- `templates/workspace/.vscode/settings.json` (editado)

## Commit

`sdd: task 003 - settings.json del workspace referencia perfiles (instructionsFilesLocations)`
