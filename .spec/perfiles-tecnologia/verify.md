# verify.md — perfiles-tecnologia

- **Feature**: `perfiles-tecnologia`
- **Rama**: `spec/perfiles-tecnologia` (HEAD `d0aac50`, árbol limpio)
- **Fecha de verificación**: 2026-12-06
- **Veredicto**: **PASS-CON-NOTAS**

> Verificación **retrospectiva**: la feature se implementó sin pasar por esta fase. Este
> documento la cierra con evidencia de disco, no con lo que declaró el developer.

---

## 1. Trazabilidad — CA-1..CA-9

| CA | Criterio | Evidencia | Resultado |
| :--- | :--- | :--- | :--- |
| CA-1 | `profiles/laravel-php/` con 3 artefactos | `Test-Path` → `instructions.md` True · `permissions.yaml` True · `gate.yaml` True | ✅ |
| CA-2 | `profiles/vue3-vite/` con 3 artefactos | `Test-Path` → `instructions.md` True · `permissions.yaml` True · `gate.yaml` True | ✅ |
| CA-3 | `instructions.md` con `applyTo` y reglas reales de cochera | `laravel-php/instructions.md:2` `applyTo: "<componente>/**/*.php"`; `:19` migraciones reversibles con `down()`; `vue3-vite/instructions.md:2` `applyTo: "<componente>/src/**/*.{vue,js}"`; `:13` Vue 3 Composition API; `:20` tarjetas como unidad visual | ✅ |
| CA-4 | `settings.json` con `chat.instructionsFilesLocations` | `templates/workspace/.vscode/settings.json:22-25` con las dos carpetas de perfil; JSON parseable | ✅ (plantilla) ⚠️ ver nota 2 |
| CA-5 | `templates/permissions/` eliminado y sin referencias | `Test-Path templates\permissions` → **False**; búsqueda de `templates/permissions` en `README.md`, `scripts/`, `.agents/`, `templates/` → **sin coincidencias** | ✅ |
| CA-6 | `validate_harness.py` COHERENTE | Ejecución: **136 comprobaciones, COHERENTE, exit 0**. Advertencia única: `$schema` colgante (pendiente 16, conocido) | ✅ |
| CA-7 | ADR-023 registrado e indexado | `.spec/_harness/ADR/023-perfiles-de-tecnologia-referenciados.md` existe; entrada en `.spec/_harness/ADR/README.md` | ✅ |
| CA-8 | Agnosticismo: ni `AGENTS.md` ni los roles mencionan tecnologías | Búsqueda `\b(laravel\|vue\|fastapi)\b\|\.php` en `AGENTS.md` y `.agents/agents/*.md` → **sin coincidencias** | ✅ |
| CA-9 | Rama + push (§7b); el humano mergea | `git log origin/main..HEAD`: 8 commits (`9133015` … `d0aac50`), incluidos los 5 `sdd: task NNN`; rama publicada en `origin/spec/perfiles-tecnologia`; merge pendiente (G3) | ✅ |

## 2. Ejecución del gate

```
== Validación del harness ==
  Comprobaciones: 136
  Parser YAML: PyYAML

  ! harness.config.json: '$schema' apunta a './.harness/harness.config.schema.json', que no existe (referencia colgante)

== COHERENTE ==
Advertencias: 1 (no bloquean)
```

Exit code: **0**. (`init.sh` no aplica como gate aquí: feature documental, sin código ejecutable;
el gate pertinente es el validador de coherencia.)

## 3. Alcance

`git diff --stat origin/main...HEAD` → **20 archivos, +625/−39**, todos dentro de la lista de
las tasks 001–005: `.spec/perfiles-tecnologia/**`, `profiles/**`, `.spec/_harness/ADR/**`,
`README.md`, `scripts/instantiate_harness.py` (5 líneas), `templates/workspace/.vscode/**` y
`.agents/policies/permissions.yaml` (1 comentario, 2 líneas).

Dos entradas son **renombrados** (`R071`, `R063`): `templates/permissions/{laravel,vue}.yaml`
→ `profiles/*/permissions.yaml`. Es exactamente lo que pedía la task 004.

Ningún commit toca `AGENTS.md`, `.harness/`, `init.sh` ni `.github/workflows/` (R4 ✅).

## 4. Regresión

Sin cambios en `tests/` ni en el gate. `validate_harness.py` mantiene sus **136**
comprobaciones (no se perdió ninguna respecto a `main`), así que no hay debilitamiento de
controles (R7 N/A).

## 5. Reglas de oro

| R | Estado | Nota |
| :--- | :--- | :--- |
| R1 | CUMPLIDA (tardía) | `scope.md` precede al código, pero sin `verify.md` hasta hoy |
| R2 | CUMPLIDA | 5 commits `sdd: task 00N`, uno por task |
| R3 | CUMPLIDA | merge pendiente de humano (G3); sin auto-merge |
| R4 | CUMPLIDA | `.agents/` solo con un comentario; `AGENTS.md` y `.harness/` intactos |
| R5 | CUMPLIDA | los 9 CA son verificables por comando u observación binaria |
| R6 | CUMPLIDA | validador ejecutado en verde, sin desactivar checks |
| R7 | N/A | sin tests en juego |
| R8 | CUMPLIDA | el diff no excede el alcance de las tasks |
| R9 | CUMPLIDA | sin secretos |
| R10 | CUMPLIDA | todo quedó en `.spec/perfiles-tecnologia/` |

## 6. Deuda técnica registrada

> Cada deuda se describe con tres datos: **qué** queda pendiente, **dónde** está, y
> **cuándo se atiende** (acción concreta y momento).

1. **Deuda: no hubo fase de verificación en su momento.** La feature se implementó y quedó
   aparcada sin `verify.md`; esta es la verificación retroactiva. **Dónde**: esta feature.
   **Cuándo se atiende**: ya atendida con este documento; queda como precedente de que un
   `PASS` puede llegar tarde, pero no puede faltar.
2. **Deuda: el `.vscode` real del workspace no tiene `chat.instructionsFilesLocations`.**
   La plantilla sí (`templates/workspace/.vscode/settings.json:22`), pero la copia instalada
   (`../.vscode/settings.json`) es anterior a ADR-023, así que **los perfiles no se activan
   en el chat**. **Dónde**: `.vscode/settings.json` del workspace. **Cuándo se atiende**:
   re-copiar `templates/workspace/.vscode/settings.json` al workspace (acción humana, 1
   comando), antes de la primera feature en un componente.
3. **Deuda: aprobaciones G1/G2 escritas por el agente.** Están en `scope.md:83` y
   `scope.md:85`, redactadas por el asistente antes de existir la regla D8 (que exige que
   las escriba el humano). Además G2 quedó registrada en `scope.md` y no en `design.md`,
   donde la lee la skill `sdd-orchestrator`. **Dónde**: `.spec/perfiles-tecnologia/scope.md`.
   **Cuándo se atiende**: ya corregido como proceso desde D8 (el humano escribe las
   aprobaciones); no se reescribe el registro histórico, porque sería evidencia falsificada.
4. **Deuda: sin arranque en frío (ADR-016).** Tasks y verificación se ejecutaron en la
   conversación del orquestador, con contexto previo. **Dónde**: tasks 001–005 y este
   `verify.md`. **Cuándo se atiende**: en la próxima feature, una conversación nueva por fase.
5. **Deuda: verificador no independiente.** Misma sesión y modelo que el developer, cuando
   `models.yaml` asigna otro modelo al verifier. Mitigación aplicada: verificación contra
   comandos y archivos, no contra declaraciones. **Dónde**: esta fase de verificación.
   **Cuándo se atiende**: ejercitar `sdd-verifier` con su modelo asignado en la próxima
   feature.
6. **Deuda: `$schema` colgante en `harness.config.json`.** **Dónde**: `harness.config.json`
   (pendiente 16 de `docs/pendientes.md`). **Cuándo se atiende**: en un PR de harness propio,
   no bloqueante.

## 7. Estado de la rama respecto a main (no bloqueante)

Al verificar, la rama estaba **9 commits adelante y 13 atrás** de `main` (base `c25cd6a`):
no incluía los PRs #2 y #3 ya mergeados. Simulación de merge con
`git merge-tree --write-tree`: **sin conflictos** — los dos archivos compartidos
(`README.md` y `.agents/policies/permissions.yaml`) cambiaron en regiones distintas, y el
árbol fusionado conserva ambos lados (las tres secciones del README y las dos
modificaciones de `permissions.yaml`).

Acción aplicada: la rama se actualizó con `main` antes del PR, de modo que el diff final
contiene solo los 21 archivos de esta feature y el validador se ejecuta sobre el estado
definitivo.

## 8. Veredicto

**PASS-CON-NOTAS** — los 9 criterios tienen evidencia verificable en disco; las 6 deudas
técnicas quedan registradas con qué, dónde y cuándo se atienden. La feature queda lista para
**G3: revisión del PR y merge por el humano** (nunca auto-merge, R3).
