# AI-Harness-Architecture

Harness SDD (Specification-Driven Development) **agnóstico de modelo**, para orquestación
multiagente sobre artefactos en disco.

La ley del repositorio es [`AGENTS.md`](./AGENTS.md). Es el archivo que **todo** agente lee como
precondición, y prevalece sobre cualquier prompt, skill o tarea.

---

## Arranque rápido

```bash
# 1. Traducir models.yaml → adaptadores de cada CLI (Claude Code, Antigravity, Codex)
bash scripts/sync-adapters.sh

# 2. Comprobar que las cuatro capas son coherentes
python scripts/validate_harness.py

# 3. Auto-diagnóstico en las 9 dimensiones del SDLC agéntico
python scripts/diagnose_harness.py --write

# 4. Gate de verificación (lint + formato + typecheck + tests + secretos)
bash init.sh
```

Detección temprana de problemas:

```bash
bash scripts/sync-adapters.sh --check   # ¿los adaptadores están desincronizados? (para CI)
python scripts/diagnose_harness.py --dimension 9   # una sola dimensión
```

---

## Arquitectura en cuatro capas

La separación estricta de capas es lo que hace el harness intercambiable de modelo: cambiar de
modelo **no** obliga a reescribir prompts.

| Capa | Ubicación | Qué contiene | ¿Menciona modelos? |
| :--- | :--- | :--- | :--- |
| **Ley** | `AGENTS.md` | Contrato compartido, reglas de oro, estándares | No |
| **Definición de rol** | `.agents/agents/*.md` | Qué hace cada agente, sus `tools`, sus `skills` | **No** (verificado en CI) |
| **Conocimiento procedimental** | `.agents/skills/*/SKILL.md` | Cómo se hace un procedimiento, bajo demanda | **No** (verificado en CI) |
| **Configuración de ejecución** | `.harness/models.yaml` | Asignación rol → modelo | **Solo aquí** |
| **Adaptadores** | `.github/agents/`, `.claude/`, `.gemini/`, `.codex/` | Traducción al vocabulario de cada CLI | Generados |

**Ruta de uso principal**: GitHub Copilot en VS Code. `sync-adapters.sh` genera
`.github/agents/*.agent.md`, incrustando la ley y el prompt del rol en cada agente, porque
los subagentes de Copilot no leen `AGENTS.md` automáticamente.

`scripts/validate_harness.py` **falla** si un prompt de rol menciona un modelo (la regla se
comprueba, no se confía), y **advierte** si el frontmatter de una skill usa campos no admitidos
por VS Code (un campo ajeno es un fallo silencioso de descubrimiento).

---

## Estructura

```
AGENTS.md                     Ley del repositorio (leída por todos los agentes)
harness.config.json           Comandos detectados, gates, guardrails
init.sh                       Gate único de verificación
.spec/                        Artefactos SDD (por feature)
.agents/
  ├── agents/                 6 roles: init, tech-lead, developer, verifier, security, harness-maintainer
  ├── skills/                 7 skills de Nivel 1
  └── policies/               Permisos deny-first + gates humanos
.harness/
  ├── models.yaml             Único punto de verdad de modelos
  ├── providers.yaml          Endpoints OpenAI-compatible
  └── routing.yaml            Fallback, errores no reintentables, alias
scripts/
  ├── sync-adapters.sh        models.yaml → adaptadores de cada CLI
  ├── validate_harness.py     Coherencia entre las cuatro capas
  ├── diagnose_harness.py     Auto-diagnóstico de 9 dimensiones
  └── harness_yaml.py         Parser YAML sin dependencias externas
```

---

## Roles y ciclo SDD

```
humano: prompt de feature
  └─ sdd-init         → scope.md                    ── G1 (humano) ──┐
       └─ sdd-tech-lead → design.md + tasks/        ── G2 (humano) ──┤
            └─ sdd-developer (× N tareas, 1 commit cada una)         │
                 └─ sdd-verifier → verify.md                        │
                      ├─ (opcional) sdd-security-reviewer           │
                      └─ veredicto ────────────────── G3 (humano) ──┘
```

Cada subagente arranca **en frío**: lee `AGENTS.md` y **solo** sus artefactos de entrada.
Los gates G1/G2/G3 exigen aprobación humana; ningún agente aprueba su propio gate.

### Skills de Nivel 1

El **agente** responde a *quién* actúa, *en qué fase* y *con qué permisos y modelo*; la
**skill** responde a *cómo* se hace un procedimiento. No es una jerarquía: son dos ejes
ortogonales, y la skill se carga **bajo demanda**, cuando su `description` encaja con la tarea.

El vínculo se declara **en una sola dirección**, en el campo `skills:` del frontmatter del rol, y
el inverso se deriva. No se escribe `used_by` en la skill (ver
[ADR-003](./.spec/_harness/ADR/003-relacion-agente-skill-como-dato-verificable.md)).

| Skill | Para qué | La declara |
| :--- | :--- | :--- |
| `sdd-orchestrator` | Delega fases, resuelve modelo por rol, respeta gates | — (es la definición del propio rol) |
| `spec-authoring` | Convierte una petición vaga en criterios verificables | `sdd-init` |
| `task-decomposition` | Diseño → tareas atómicas de un commit | `sdd-tech-lead` |
| `adr-record` | Registra decisiones con alternativas y consecuencias | `sdd-tech-lead` |
| `gate-runner` | Ejecuta e interpreta `init.sh`; clasifica el fallo | `sdd-developer`, `sdd-verifier` |
| `verify-report` | Produce `verify.md` con evidencia y veredicto | `sdd-verifier` |
| `security-review` | Checklist de seguridad sobre el diff | `sdd-security-reviewer`, `sdd-verifier` |
| `model-switching` | Cambia el modelo de un rol; diagnostica 401/402/403 | Humano (fuera del ciclo SDD) |

`scripts/validate_harness.py` **falla** si un rol declara una skill inexistente o cita en su
procedimiento una skill que no declaró, y **advierte** si una skill queda huérfana o si su
frontmatter usa campos no admitidos.

---

## Cambiar el modelo de un rol

Edita **una línea** en `.harness/models.yaml` y resincroniza:

```yaml
# .harness/models.yaml
roles:
  sdd-developer:
    model: "claude-sonnet-5"   # ← el único cambio
    runtime: "copilot"
```

```bash
bash scripts/sync-adapters.sh && python scripts/validate_harness.py
```

Los prompts, los artefactos SDD y los adaptadores no se tocan.

### Catálogo de modelos: DOS procedencias

El nombre del modelo se valida contra el **catálogo del runtime**, no contra la
documentación de una API. En GitHub Copilot hay dos vías distintas, y confundirlas
es un error real que se cometió al construir este harness:

| Procedencia | Cómo llega | Dónde se ve |
| :--- | :--- | :--- |
| **Nativo** | Lo sirve GitHub | `models.json` del `workspaceStorage` (`model_picker_enabled`) |
| **Extensión** | `languageModelChatProviders` de una extensión | `package.json` de la extensión |

#### Nativos confirmados en este entorno

`claude-sonnet-5`, `gpt-5.6-terra`, `gpt-5.3-codex`, `gpt-5.4`, `gpt-5.4-mini`,
`gemini-3.8-flash`, `claude-haiku-4.5`, `mai-code-1.1-flash`.

> Nota: `gpt-5.3-codex` **existe en Copilot** aunque no figure en la documentación de
> la API de OpenAI. Son catálogos distintos.

#### Aportados por extensión

| Modelo | Extensión | Cómo referenciarlo |
| :--- | :--- | :--- |
| **DeepSeek V4 Flash** | `DenizhanDaklr.copilot-vscode-deepseek` | `model: "DeepSeek V4 Flash (deepseek)"` + `model_id` |

**DeepSeek V4 Flash está operativo y con saldo**, usando tool calling (verificado por el
propio uso: `run_in_terminal`, `replace_string_in_file`, etc.). El agente
`.github/agents/sdd-verifier.agent.md` aparece correctamente en el selector de agentes del chat,
lo que confirma que el frontmatter acepta el nombre cualificado de un modelo aportado por
extensión.

Las decisiones sobre este punto están registradas en
[`.spec/_harness/ADR/`](./.spec/_harness/ADR/README.md).

El catálogo completo y su procedencia están en `.harness/models.yaml` → `catalog.copilot`.

### Errores del proveedor

| Código | Significado | Acción |
| :--- | :--- | :--- |
| **401** | Credencial inválida | Revisar la configuración del proveedor en la extensión |
| **402** | **Saldo/cuota agotados** | Recargar crédito o usar fallback. Es facturación, **no** un bug del prompt |
| **403** | Modelo no permitido | Revisar allowlist o cambiar de modelo |
| **404** | Modelo inexistente | Nombre mal escrito. Consulta el catálogo en `models.yaml` |
| **429** / **5xx** | Rate limit / fallo del proveedor | Reintento con backoff (ya configurado) |

Detalle completo en la skill `model-switching`.

---

## Estado del harness

Última ejecución de `python scripts/diagnose_harness.py`:

| # | Dimensión | Puntuación |
| :-- | :--- | :--- |
| 1 | Ingeniería de contexto | 4/4 |
| 2 | Adopción de herramientas | 4/4 |
| 3 | Integración en el workflow | 4/4 |
| 4 | Revisión de código con IA | 4/4 |
| 5 | Controles de governance | 4/4 |
| 6 | Cobertura de skills | 4/4 |
| 7 | Autonomía agéntica | 4/4 |
| 8 | Generación de tests | 4/4 |
| 9 | Gates de CI/CD con IA | 3/4 |

**35/36 (97%)** — Niveles 1 y 2 alcanzados, con una salvedad: los checks de `lint`, `format`,
`typecheck`, `tests`, `secrets` y `guardrails` están **inertes** hasta que exista código y un
repositorio git. La dimensión 9 ya está penalizada por ello; el informe completo lista qué falta.

Informe completo: [`.spec/_harness/diagnostic.md`](./.spec/_harness/diagnostic.md).

---

## Guías operativas de flujo de trabajo

Antes de lanzar agentes, lee la guía que corresponde a tu trabajo:

- **[docs/flujo-componentes.md](./docs/flujo-componentes.md)** — desarrollar o mantener
  componentes (backend, frontend, futuros): ciclo SDD con gates, bugfixes, features
  cross-componente, re-instanciación, componentes nuevos y manejo de fallos.
- **[docs/flujo-mantenimiento-harness.md](./docs/flujo-mantenimiento-harness.md)** —
  cambiar el propio harness: los dos modos (feature SDD del harness vs. mantenimiento
  directo con `harness-maintainer`), sus límites y la propagación a componentes.
- **[docs/ejecucion-harness-maintainer-tarea-002.md](./docs/ejecucion-harness-maintainer-tarea-002.md)** —
  caso real de ejecución del agente `harness-maintainer` sobre la tarea 002 de
  `perfiles-por-componente` (registro `.harness/components.yaml`): precondiciones, prompt,
  validaciones, commit, revisión humana, PR #11 y verificación posterior al merge.

Las dos guías abren con la tabla «¿En qué estoy trabajando?» para que el ámbito (harness vs.
componente) nunca sea ambiguo.

---

## Workspace de desarrollo (layout, comandos y agentes)

El harness gobierna componentes que viven **junto a él** en una carpeta de workspace sin
versionar (ADR-020):

```
workspace/                     ← carpeta padre, NO es un repo git
├── ai-harness-architecture/   ← este repo: ley, agentes, políticas y herramientas
├── backend/                   ← componente (instancia: ley + gate + .spec/, SIN agentes)
├── frontend/                  ← componente (idem)
└── .vscode/                   ← comandos y agentes del workspace (copia MANUAL, ver abajo)
```

**Los agentes no se duplican en los componentes** (ADR-022). El desarrollo se gobierna
desde el harness: el humano abre VS Code en la **raíz del workspace**, selecciona el agente
del harness en el chat y le indica en el prompt a qué componente aplica la feature
(ej. *"Feature `qr-publico`, componente backend: …"*). El agente escribe los artefactos en
`<componente>/.spec/<feature>/`. Una fase = una conversación nueva (ADR-016).

### Paso manual obligatorio: el `.vscode` del workspace

El harness no escribe fuera de sí mismo. Copia la plantilla **una sola vez** por workspace:

```powershell
Copy-Item -Recurse ai-harness-architecture/templates/workspace/.vscode ./.vscode
```

| Archivo | Qué habilita |
| :--- | :--- |
| `settings.json` | Los agentes del harness en el chat de Copilot (`chat.agentFilesLocations` → `ai-harness-architecture/.github/agents`) |
| `tasks.json` | Comandos *Harness: …* — validar coherencia, sincronizar adaptadores, instanciar backend/frontend/genérico, verificar instancias — y *Gate: …* — `bash init.sh` de cada componente |

Ajustes posibles tras copiar: la ruta de Git Bash en las tareas `bash`
(`windows.options.shell.executable`) y los nombres de carpeta si tus componentes no se
llaman `backend`/`frontend`.

### Agregar un componente nuevo

1. Ejecuta **Harness: instanciar componente (genérico)** (o el del stack, si existe).
2. **PR humana en este repo**: agrega las rutas del componente a
   `.agents/policies/permissions.yaml`. Los fragmentos de referencia por stack están en
   [`profiles/<stack>/permissions.yaml`](./profiles/) (ADR-023).
3. Lanza `sdd-init` en conversación **nueva** (ADR-016), indicando el componente en el prompt.

---

## Perfiles de tecnología

El harness es agnóstico de tecnología: la ley, los roles y la configuración de modelos no
mencionan stacks. Las reglas específicas de cada tecnología viven en **perfiles**, como
datos opt-in que el proyecto referencia sin copiar (ADR-023):

```
profiles/
└── <stack>/                  # p. ej. laravel-php, vue3-vite
    ├── instructions.md       # reglas de codificación del stack (frontmatter applyTo)
    ├── permissions.yaml      # fragmento de rutas por rol para permissions.yaml
    └── gate.yaml             # comandos del gate del componente (lint/format/typecheck/tests)
```

Perfiles incluidos: [`laravel-php`](./profiles/laravel-php/) y
[`vue3-vite`](./profiles/vue3-vite/).

### Aplicar un perfil (manual, dos pasos)

1. **Instructions en el chat**: la plantilla `.vscode/settings.json` del workspace ya
   referencia los perfiles vía `chat.instructionsFilesLocations`. El `applyTo` de cada
   `instructions.md` usa el placeholder `<componente>/…` (relativo al workspace).
2. **Permisos**: PR humana agregando las rutas de `profiles/<stack>/permissions.yaml` a
   `.agents/policies/permissions.yaml`.

### Crear un perfil nuevo (ejemplo: fastapi-python)

1. Crea `profiles/fastapi-python/` con los tres artefactos:
   - `instructions.md` con frontmatter `applyTo: "<componente>/**/*.py"` y las reglas del
     stack (FastAPI, Pydantic, pytest…).
   - `permissions.yaml` con las rutas del árbol (`app/**`, `tests/**`, `alembic/**`…).
   - `gate.yaml` con los comandos (`ruff check`, `ruff format --check`, `mypy`, `pytest`).
2. Añade la carpeta del perfil a `chat.instructionsFilesLocations` en
   `templates/workspace/.vscode/settings.json`.
3. Todo por PR humana: los perfiles son parte del harness (R4).

---

## Requisitos

- **Bash** (Git Bash o WSL) para `init.sh` y `sync-adapters.sh`.
- **Python 3.10+** para los scripts.
- Opcionales, y cada uno mejora un check del gate: `gitleaks`, `ruff`, `mypy`, `pytest`, `git`.
- `scripts/harness_yaml.py` no requiere dependencias: usa PyYAML si está, y si no, un parser
  interno (así el harness funciona en imágenes mínimas y entornos air-gapped).
