# Tarea 006 — Apuntar la plantilla del workspace a la salida generada

- **Feature**: `perfiles-por-componente`
- **Ejecutor**: `harness-maintainer` (toca `templates/`, R4)
- **Criterios de scope**: AC-8
- **Depende de**: 004
- **Estimación**: S
- **Rama**: `chore/generacion-instructions-componentes`

## Objetivo

Hacer que la plantilla del workspace consuma las instrucciones generadas.

## Archivos

- `templates/workspace/.vscode/settings.json` (modificar)

## Criterio de aceptación

- [ ] **AC-8.1**: `chat.instructionsFilesLocations` apunta a la carpeta generada y solo a ella
      Verificación: JSONC parseable (sin comentarios) y la clave contiene `ai-harness-architecture/.github/instructions` como única entrada
- [ ] **AC-8.2**: los directorios de perfil ya no están en la lista
      Verificación: la clave no contiene ninguna ruta bajo `/profiles/`
- [ ] **AC-8.3** (humano): el chat lista los cuatro generados
      Verificación: tras copiar la plantilla al workspace y recargar la ventana, *Chat: Open Customizations → Instructions* muestra `backend`, `backend-testing`, `frontend`, `frontend-testing` (captura)

## Evidencia para el Verifier

El diff de la clave `chat.instructionsFilesLocations`; el parseo del JSONC; y la captura del editor
con los cuatro archivos listados.

## Notas de implementación

- Quitar `profiles/**` de `instructionsFilesLocations` es deliberado (design §3.4): esas plantillas
  tienen el token y nunca aplicarían; una entrada inerte confunde más que su ausencia.
- Añadir al comentario de cabecera que la copia al workspace sigue siendo manual.
- Commit con trailer `Rol: harness-maintainer`.

## Fuera de alcance de esta tarea

Escribir la salida generada (tarea 004), añadir tareas nuevas al `tasks.json` del workspace (queda
como trabajo futuro, design §9) y documentar en `README.md` (tarea 007).
