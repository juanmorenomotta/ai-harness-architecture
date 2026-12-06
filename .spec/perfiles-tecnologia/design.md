# design.md — perfiles-tecnologia

> Entrada: [scope.md](./scope.md) (aprobado en G1, 2026-12-01).
> Esta fase descompone el scope en diseño técnico y tareas atómicas.

## Diseño

### 1. Estructura de un perfil

```
ai-harness-architecture/
└── profiles/
    ├── laravel-php/
    │   ├── instructions.md    # reglas de codificación del stack (con frontmatter applyTo)
    │   ├── permissions.yaml   # fragmento de rutas por rol (absorbe templates/permissions/laravel.yaml)
    │   └── gate.yaml          # comandos del gate del componente para este stack
    └── vue3-vite/
        ├── instructions.md
        ├── permissions.yaml
        └── gate.yaml
```

**Principio de capas (se mantiene):** `profiles/` es una carpeta de **datos opt-in**, al
mismo nivel que `templates/`. La ley (`AGENTS.md`), los roles (`.agents/agents/`) y la
configuración de modelos (`.harness/`) no mencionan tecnologías. Un proyecto usa un perfil
solo si el humano lo referencia — el harness no lo impone.

### 2. `instructions.md` — formato

Frontmatter compatible con las instructions de Copilot, con `applyTo` **relativo al
workspace** (porque el agente opera desde la raíz del workspace, ADR-022):

```markdown
---
applyTo: "<componente>/**/*.php"
---
- Regla 1 del stack…
- Regla 2 del stack…
```

Nota de diseño: el placeholder `<componente>` se documenta en el README; el workspace lo
resuelve porque `chat.instructionsFilesLocations` apunta al perfil y el patrón se evalúa
contra la raíz del workspace. El contenido deriva de las reglas reales de cochera:

- `laravel-php/instructions.md` ← `backend.instructions.md` + reglas backend de
  `copilot-instructions.md` (Laravel 11, PHP 8.2, Eloquent, Sanctum, PHPUnit 10).
- `vue3-vite/instructions.md` ← `frontend.instructions.md` + reglas frontend de
  `copilot-instructions.md` (Vue 3 Composition API, Vite, Pinia, tarjetas responsive).

### 3. `permissions.yaml` — formato (movido, sin cambio de contenido)

El contenido de `templates/permissions/laravel.yaml` y `vue.yaml` se **mueve** a
`profiles/<stack>/permissions.yaml` tal cual (fragmento de rutas por rol, comentarios de
uso incluidos). `templates/permissions/` se elimina. Referencias a actualizar:

- `README.md` (sección «Agregar un componente nuevo» y la nueva sección de perfiles).
- `scripts/instantiate_harness.py` (mensaje final: apuntar a `profiles/`).

### 4. `gate.yaml` — formato nuevo

Comandos del gate por stack, consumibles por el humano al escribir la rama del stack en el
`init.sh` del componente (y en el futuro por tooling):

```yaml
stack: laravel-php
gate:
  lint: "vendor/bin/pint --test"
  format: "vendor/bin/pint --test"
  typecheck: "vendor/bin/phpstan analyse --no-progress"
  tests: "vendor/bin/phpunit"
notes:
  - "phpunit global de XAMPP esta roto: usar siempre vendor/bin/phpunit"
```

### 5. `settings.json` del workspace

Se añade `chat.instructionsFilesLocations` (mismo mecanismo declarativo que ya usa
`chat.agentFilesLocations`):

```jsonc
"chat.instructionsFilesLocations": {
  "ai-harness-architecture/profiles/laravel-php": true,
  "ai-harness-architecture/profiles/vue3-vite": true
}
```

Se referencia por **carpeta de perfil** (no por glob), porque el mecanismo de ubicaciones
es por directorio (riesgo R1 del scope mitigado por diseño).

### 6. ADR-023

Registra: perfiles como datos opt-in, referenciados no copiados (D1), ubicación
`profiles/` (D2), absorción de `templates/permissions/`, y el contraste con la alternativa
de copiar instructions al componente (descartada: duplicación que diverge, ADR-022).

## Tareas

| Task | Archivo | Contenido |
| :--- | :--- | :--- |
| 001 | `profiles/laravel-php/` | Crear los 3 artefactos del perfil Laravel |
| 002 | `profiles/vue3-vite/` | Crear los 3 artefactos del perfil Vue |
| 003 | `templates/workspace/.vscode/settings.json` | Añadir `chat.instructionsFilesLocations` |
| 004 | Limpieza de referencias | Eliminar `templates/permissions/`; actualizar `README.md` (sección perfiles + cómo crear uno nuevo, ej. fastapi-python) y mensaje de `instantiate_harness.py` |
| 005 | ADR-023 + verificación | ADR-023, índice de ADRs, `validate_harness.py` COHERENTE, greps de CA-5/CA-8 |
