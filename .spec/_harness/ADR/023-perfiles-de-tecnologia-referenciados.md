# ADR-023 — Perfiles de tecnología referenciados, no copiados

> **Nota de reemplazo (2026-12-10)**: el **modelo** de este ADR sigue vigente (los perfiles son
> datos opt-in, se referencian y no se copian). Su **enlace de activación** queda reemplazado por
> [ADR-024](./024-resolucion-de-rutas-por-componente.md): el editor descubre solo
> `*.instructions.md` y evalúa `applyTo` como glob literal, así que un token `<componente>` no casa
> con ningún archivo. La resolución pasa a un registro central y una salida generada.
> No se reescribe el contenido histórico de este ADR.

- **Fecha**: 2026-12-01
- **Estado**: `aceptada` · **Implementación**: **HECHA** (tasks 001–005, pendiente de verificación humana)
- **Decisor**: Juan Moreno (responsable del harness)
- **Feature**: `perfiles-tecnologia` (primera feature del harness ejecutada con ciclo SDD completo)
- **Tareas afectadas**: `profiles/laravel-php/`, `profiles/vue3-vite/` (nuevos),
  `templates/workspace/.vscode/settings.json` (editado), `templates/permissions/` (eliminado),
  `README.md`, `scripts/instantiate_harness.py` (mensaje), `.agents/policies/permissions.yaml`
  (comentario)

## Contexto

El harness promete ser **agnóstico de modelo y de tecnología**. Pero al aplicarlo al
proyecto cochera apareció un hueco: las reglas de codificación por stack (el equivalente
de los `.github/instructions/*.instructions.md` del proyecto) no tenían hogar reutilizable
en el harness. Existían los fragmentos de permisos por stack (`templates/permissions/`,
ADR-022), pero no las **instrucciones** ni los **comandos del gate** por tecnología.

Escenario motivador declarado por el responsable: añadir un futuro componente backend en
Python/FastAPI debe ser crear un perfil, no reescribir reglas en cada proyecto.

Tres decisiones del responsable (2026-12-01, registradas en el scope):

- **D1**: las instructions se **referencian** desde el harness vía
  `chat.instructionsFilesLocations` del workspace; no se copian al componente.
- **D2**: los perfiles viven en `profiles/<stack>/` (primer nivel).
- **D4**: stacks de esta entrega: `laravel-php` y `vue3-vite` (los reales del proyecto);
  `fastapi-python` queda como ejemplo documentado de extensión.

## Decisión

**Los perfiles de tecnología son datos opt-in del harness: `profiles/<stack>/` con tres
artefactos (`instructions.md`, `permissions.yaml`, `gate.yaml`). Se referencian desde el
workspace; nunca se copian a los componentes. `templates/permissions/` queda absorbido por
los perfiles.**

### Estructura

```
profiles/<stack>/
├── instructions.md    # reglas de codificación; frontmatter applyTo: "<componente>/…"
├── permissions.yaml   # fragmento de rutas por rol (PR humana → permissions.yaml del harness)
└── gate.yaml          # comandos del gate del componente (lint/format/typecheck/tests)
```

### Por qué referenciadas y no copiadas

Es la misma lección que ADR-022 (agentes solo en el harness): **un dato crítico en copias
que pueden diverger en silencio**. Si cada componente llevara su copia de
`backend.instructions.md`, actualizar una regla exigiría tocar N repos sin que nada lo
detecte. Referenciadas, hay una sola fuente: el perfil.

El mecanismo es el nativo de VS Code: `chat.instructionsFilesLocations` en
`.vscode/settings.json` del workspace apunta a las carpetas de perfil, igual que
`chat.agentFilesLocations` apunta a los agentes del harness (ADR-022).

### `applyTo` relativo al workspace

Las instrucciones operan con cwd = raíz del workspace (ADR-022), así que el frontmatter
usa el placeholder `<componente>/` (p. ej. `<componente>/**/*.php`), que el humano o la
documentación resuelven a la carpeta real (`backend/`).

### Absorción de `templates/permissions/`

Los fragmentos de permisos por stack pasan a ser un artefacto más del perfil
(`permissions.yaml`). Tener dos hogares por stack (`templates/permissions/` + perfiles)
sería otra copia divergente. Referencias actualizadas: `README.md`,
`instantiate_harness.py`, `tasks.json` del workspace, comentario de `permissions.yaml`.

## Alternativas consideradas

| Alternativa | Pros | Contras | Por qué se descarta |
| :--- | :--- | :--- | :--- |
| **A. Copiar instructions al componente** (`.github/instructions/`) | Detección nativa de VS Code sin configuración | N copias que divergen en silencio | Es el patrón que ADR-022 eliminó para agentes |
| **B. Perfiles bajo `templates/`** | Menos carpetas de primer nivel | `templates/` es para instalar/copiar (`.vscode`); los perfiles se **referencian**, no se instalan — carpetas con semántica distinta | Mezclar ambos confunde la operación |
| **C. Que el instanciador aplique el perfil (`--profile`)** | Cero pasos manuales | Acoplaría el instanciador a stacks concretos; prematuro | La aplicación manual es consistente con ADR-022 (el `.vscode` también es manual); la automatización puede venir después con evidencia de uso |
| **D. Perfiles referenciados en `profiles/<stack>/`** | Una fuente por stack; agnosticismo intacto; añadir un stack = una carpeta + PR | Requiere `settings.json` del workspace configurado (ya es paso obligatorio) | — (la elegida) |

## Consecuencias

**Positivas**
- Una sola fuente de reglas por stack; actualizar una regla = un solo archivo.
- El agnosticismo queda **verificable**: `AGENTS.md` y `.agents/agents/` no mencionan
  tecnologías (CA-8, comprobado con grep).
- Añadir un stack nuevo (p. ej. `fastapi-python`) es crear 3 archivos + 1 línea en
  `settings.json`, todo por PR humana (R4).
- `gate.yaml` deja listo el material para la rama PHP/JS del `init.sh` (pendiente 5).

**Negativas / deuda asumida**
- La aplicación del perfil es **manual** (settings.json + PR de permisos). Es deliberado;
  la automatización (`--profile`) queda como mejora futura con evidencia de uso.
- `chat.instructionsFilesLocations` se referencia por **carpeta**, no por glob (riesgo R1
  del scope resuelto por diseño).
- El placeholder `<componente>` en `applyTo` requiere que el humano lo resuelva al crear
  el perfil o al documentar el componente; VS Code evalúa el patrón tal cual desde la raíz
  del workspace.

**Neutrales**
- `templates/permissions/` desaparece; su contenido sobrevive intacto en los perfiles.
- No se tocan roles, skills, modelos ni la ley base.

## Cómo revertir esta decisión

Restaurar `templates/permissions/` y eliminar `profiles/`. Se pierde la fuente única por
stack. Barato de ejecutar; el riesgo (deriva entre copias) es alto.

## Cómo se verificó

| CA del scope | Resultado |
| :--- | :--- |
| CA-1 `profiles/laravel-php/` con 3 artefactos | ✅ task 001 (commit `d1e2851`) |
| CA-2 `profiles/vue3-vite/` con 3 artefactos | ✅ task 002 (commit `8425d99`) |
| CA-3 instructions derivadas de reglas reales de cochera | ✅ Laravel: migraciones reversibles, Feature tests, `php artisan test --testdox`, QR en SVG; Vue: Composition API, tarjetas responsive, tokens centralizados |
| CA-4 `chat.instructionsFilesLocations` en settings.json | ✅ task 003 (commit `23e28e7`), JSON parseable |
| CA-5 `templates/permissions/` eliminado, sin referencias | ✅ task 004 (commit `f419dab`), grep sin resultados fuera de `.spec/` histórico y ADRs |
| CA-6 `validate_harness.py` COHERENTE | ✅ 136 comprobaciones, exit 0 |
| CA-7 ADR-023 registrado e indexado | ✅ este archivo + índice |
| CA-8 agnosticismo verificado | ✅ `grep -iE "laravel\|vue\|fastapi\|php" AGENTS.md .agents/agents/` sin resultados |
| CA-9 rama + push (§7b) | ✅ rama `spec/perfiles-tecnologia`; merge humano pendiente (G3) |

## Referencias

- ADR-022 (agentes solo en el harness; `.vscode` del workspace), ADR-021 (permisos por
  stack, refinada aquí y en ADR-022), ADR-013 (contrato versionado; reglas de QR/contrato
  en las instructions)
- `profiles/`, `templates/workspace/.vscode/settings.json`, `README.md`
- `.spec/perfiles-tecnologia/` (scope aprobado G1, diseño aprobado G2)
