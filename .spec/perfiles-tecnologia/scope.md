# scope.md — perfiles-tecnologia

## Feature

`perfiles-tecnologia` — perfiles de tecnología reutilizables en el harness.

## Intención

El harness es agnóstico de modelo y de tecnología (su promesa fundacional). Hoy, sin
embargo, las reglas específicas de un stack (Laravel, Vue 3, FastAPI…) no tienen hogar en
el harness: las plantillas de permisos por stack existen (`templates/permissions/`), pero
las **instrucciones de codificación** por tecnología — el equivalente de los
`.github/instructions/*.instructions.md` del proyecto cochera — no existen como artefacto
reutilizable. Cada proyecto que use el harness tendría que reescribirlas.

Esta feature introduce **perfiles de tecnología**: un paquete de datos por stack que un
proyecto referencia sin copiar, preservando el agnosticismo del harness (los perfiles son
datos opt-in, no ley) y el patrón anti-duplicación de ADR-022.

## Decisiones del responsable (ya tomadas, 2026-12-01)

| # | Decisión |
| :--- | :--- |
| D1 | Las instructions de un componente se **referencian** desde el harness vía `settings.json` del workspace (`chat.instructionsFilesLocations`); **no se copian** al componente |
| D2 | Los perfiles viven en `ai-harness-architecture/profiles/<stack>/` (carpeta de primer nivel) |
| D3 | Esta feature cubre **solo** los perfiles; la migración de SPECs del proyecto cochera es una feature aparte |
| D4 | Stacks de esta feature: `laravel-php` y `vue3-vite` (los reales del proyecto cochera). `fastapi-python` queda como ejemplo de extensión documentada, **no** se implementa |

## Alcance

1. Estructura `profiles/<stack>/` con tres artefactos por perfil:
   - `instructions.md` — reglas de codificación del stack (patrones, pruebas, convenciones), aptas para `chat.instructionsFilesLocations` (con frontmatter `applyTo`).
   - `permissions.yaml` — fragmento de rutas por rol (contenido de `templates/permissions/<stack>.yaml`, **movido** al perfil).
   - `gate.yaml` — comandos del gate del componente para ese stack (lint, format, typecheck, tests).
2. Perfil `laravel-php`: contenido derivado de las reglas reales del proyecto cochera
   (`.github/instructions/backend.instructions.md`, `copilot-instructions.md`).
3. Perfil `vue3-vite`: idem desde `frontend.instructions.md`.
4. `templates/workspace/.vscode/settings.json` actualizado con
   `chat.instructionsFilesLocations` referenciando los perfiles.
5. Eliminación de `templates/permissions/` (su contenido pasa a los perfiles; referencias
   actualizadas en `README.md` y `instantiate_harness.py`).
6. Documentación: sección en `README.md` («Perfiles de tecnología: cómo se aplica uno y
   cómo se crea uno nuevo, p. ej. fastapi-python») y ADR-023 registrando la decisión.

## No-objetivos

- Migrar SPEC-001..N, planes e informes del proyecto cochera a `.spec/` (feature aparte).
- Implementar el perfil `fastapi-python` (solo se documenta cómo se crearía).
- Que el instanciador aplique perfiles automáticamente (`--profile`); la aplicación es
  paso manual del humano (consistente con ADR-022: el `.vscode` del workspace también es manual).
- Tocar la ley base (`AGENTS.md`) ni las reglas R1–R10.

## Criterios de aceptación (verificables)

| # | Criterio | Verificación |
| :--- | :--- | :--- |
| CA-1 | Existe `profiles/laravel-php/` con `instructions.md`, `permissions.yaml`, `gate.yaml` | `Test-Path` de los 3 archivos |
| CA-2 | Existe `profiles/vue3-vite/` con los mismos 3 artefactos | `Test-Path` |
| CA-3 | `instructions.md` de cada perfil tiene frontmatter con `applyTo` y contenido derivado de las reglas reales de cochera | Inspección: contiene las reglas de stack (Laravel: migraciones reversibles, Feature tests; Vue: Composition API, tarjetas responsive) |
| CA-4 | `settings.json` de la plantilla workspace incluye `chat.instructionsFilesLocations` apuntando a los perfiles | JSON parseable; clave presente |
| CA-5 | `templates/permissions/` ya no existe; `README.md` e `instantiate_harness.py` no la referencian | `grep -r "templates/permissions"` sin resultados en código/docs del harness |
| CA-6 | `python scripts/validate_harness.py` → **COHERENTE** (exit 0) | Ejecución real |
| CA-7 | ADR-023 registrado e indexado en `.spec/_harness/ADR/README.md` | Archivo existe y entrada en índice |
| CA-8 | El harness sigue sin mencionar tecnologías en `AGENTS.md` ni en `.agents/agents/` | `grep -iE "laravel|vue|fastapi|php" AGENTS.md .agents/agents/` sin resultados |
| CA-9 | Trabajo en rama `spec/perfiles-tecnologia` + push de rama (regla §7b); el humano mergea | Historia git |

## Riesgos

- **R1**: `chat.instructionsFilesLocations` podría no admitir globs; si solo admite rutas de
  carpeta, la referencia será por carpeta de perfil y se documentará el formato exacto
  verificado en VS Code.
- **R2**: las instrucciones referenciadas aplican con cwd = workspace; los patrones
  `applyTo` deben ser relativos al workspace (`backend/**/*.php`) — distinto del formato
  original de cochera (`**/*.php` dentro del repo). Se verificará con una prueba real.

## Fuente

Conversación con el responsable el 2026-12-01 (decisiones D1–D4). Reglas de stack de
origen: `cochera/.github/instructions/*.instructions.md` y `cochera/.github/copilot-instructions.md`.

---

Aprobado por: Juan Moreno — 2026-12-01 (gate G1)

Aprobado por: Juan Moreno — 2026-12-01 (gate G2: design.md + tasks/)
