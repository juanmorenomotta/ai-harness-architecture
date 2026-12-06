# Flujo de mantenimiento del harness — guía operativa

> **Para quién**: el humano responsable del harness, cuando hay que cambiar el propio
> harness — ya sea una **feature nueva del harness** (con ciclo SDD y los 5 roles) o un
> **mantenimiento directo de la maquinaria** (con el rol `harness-maintainer`).
> **Regla de oro**: el maintainer es el único rol que escribe en la maquinaria del
> harness, y todo su trabajo pasa por PR con revisión humana (ADR-007).

---

## 1. ¿En qué estoy trabajando?

Antes de lanzar al maintainer, verifica las señales. Mantener el harness **no** es
desarrollar un componente — la confusión entre ambos es el error de ámbito más caro.

| Señal | Mantenimiento del harness | Desarrollo de componente |
| :--- | :--- | :--- |
| **Prompt declara** | `…, del harness: …` | `…, componente backend: …` |
| **Rama** | `spec/<slug>` (feature SDD) o `chore/`/`fix/` (mantenimiento) en `ai-harness-architecture` | `spec/`, `fix/` en `backend/` o `frontend/` |
| **Artefactos SDD** | `ai-harness-architecture/.spec/<feature>/` | `<componente>/.spec/<feature>/` |
| **Archivos que tocará** | `docs/`, `README.md` (developer) o `scripts/`, `.harness/`, `.agents/`, `init.sh`, `harness.config.json` (maintainer) | código del componente (`backend/app/**`, `frontend/src/**`…) |
| **Rol que invocas** | los 5 roles SDD (modo A) o `harness-maintainer` (modo B) — ver §2 | los 5 roles SDD (ver [guía de componentes](./flujo-componentes.md)) |

Si tu cambio toca `AGENTS.md` o `.github/workflows/`: **no es trabajo del maintainer**.
Esos archivos son solo humanos (R4, AGENTS.md §9).

---

## 2. Los dos modos de trabajo sobre el harness

El harness se cambia de dos formas distintas. Elegir mal el modo es un error de proceso:
una feature sin SDD es *vibe coding* sobre el molde; un chore con ciclo completo es
burocracia innecesaria.

### Modo A — Feature del harness (ciclo SDD completo)

Cuando el cambio es una **capacidad nueva o un cambio de alcance** del harness (p. ej.
perfiles de tecnología, estas guías de flujo), aplica R1: sin `scope.md`, `design.md` y
`tasks/` no se escribe nada. Se usan los **5 roles SDD** con ámbito `del harness` — es
exactamente el flujo que produjo `.spec/guias-flujo-trabajo/`:

```
sdd-init        → ai-harness-architecture/.spec/<feature>/scope.md        → G1 (humano)
sdd-tech-lead   → design.md + tasks/                                      → G2 (humano)
sdd-developer   → implementa, 1 task = 1 commit "sdd: task NNN - …"
sdd-verifier    → .spec/<feature>/verify.md                               → G3 (merge humano del PR)
```

Prompt literal de arranque (modo A):

```
Feature <slug>, del harness: <requerimiento>. Lee AGENTS.md y escribe
.spec/<slug>/scope.md según tu rol.
```

### Modo B — Mantenimiento directo (harness-maintainer)

Cuando el cambio es **acotado y ya decidido** — un bug en un script, una sincronización de
adaptadores, un bump de modelo, una rama nueva del gate aprobada por ADR — no hay feature
que especificar: el `harness-maintainer` trabaja en rama `chore/` o `fix/` y su diff va a
PR con revisión humana. Sin `tasks/`, sin gates G1–G3 (la revisión del PR **es** el gate).

### ¿Cuál modo? Tabla de decisión

| Pregunta | Modo A (SDD) | Modo B (maintainer) |
| :--- | :--- | :--- |
| ¿Es una capacidad nueva o cambia el alcance? | Sí | No |
| ¿Ya hay un ADR o decisión que lo autoriza? | No hace falta | Sí, recomendable |
| ¿Quién escribe el `.spec/`? | `sdd-init` / `sdd-tech-lead` | No hay `.spec/` |
| ¿Quién implementa? | `sdd-developer` | `harness-maintainer` |

**Regla de frontera entre roles**: si una task del modo A necesita tocar la maquinaria
(`scripts/`, `.harness/`, `.agents/`, `init.sh`, `harness.config.json`), el `sdd-developer`
**no puede** — sus permisos no lo cubren (`permissions.yaml`). Esa task la ejecuta el
`harness-maintainer` dentro de la misma feature, o se mueve a un PR de harness separado.
Ejemplo real: en esta época el developer documenta (`docs/`, `README.md`); el día que el
gate necesite su rama PHP, la escribirá el maintainer.

---

## 3. Qué mantiene el harness-maintainer

Tomado literal de `.agents/policies/permissions.yaml` (la fuente de verdad, no esta tabla):

| Puede escribir | Jamás puede escribir |
| :--- | :--- |
| `scripts/**` (herramientas del harness) | `AGENTS.md` — la ley es solo humana |
| `.harness/**` (modelos, proveedores, routing, versión) | `.github/workflows/**` — CI es solo humano |
| `.agents/**` (roles, skills, políticas) | `.spec/**/verify.md` de ninguna feature |
| `init.sh` — puede **ampliar** el gate, nunca vaciarlo (ADR-017) | |
| `harness.config.json` | |

El validador hace reales estos límites: `validate_harness.py` comprueba que el maintainer
conserva las rutas protegidas y que `init.sh` no pierde ninguna comprobación obligatoria
(ADR-017: *un límite es real cuando es capacidad ausente, no cuando es una instrucción*).

---

## 4. Flujo paso a paso (modo B)

> El flujo del **modo A** es el ciclo SDD estándar, idéntico al de los componentes:
> está documentado paso a paso en
> [flujo-componentes.md §2](./flujo-componentes.md), con la salvedad de que el ámbito es
> `del harness` y el `.spec/` vive en `ai-harness-architecture/.spec/<feature>/`.
> Esta sección cubre el modo B (mantenimiento directo con `harness-maintainer`).

1. **Detectar la necesidad**: bug en un script, rol nuevo, gate nuevo, modelo nuevo,
   plantilla nueva. Si viene de una feature fallida, lee primero la §4 — hay una
   prohibición expresa.
2. **Conversación nueva** (ADR-016), agente `harness-maintainer`, prompt con ámbito
   declarado. Ejemplo literal:

   ```
   Del harness: agrega la rama PHP al gate init.sh (pint, phpstan, phpunit),
   segun lo decidido en ADR-017 y los comandos de profiles/laravel-php/gate.yaml.
   Trabaja en rama chore/gate-php y deja el diff listo para PR.
   ```
3. **El maintainer trabaja en rama** (`chore/…`, `fix/…` o `spec/…`) y deja el diff.
4. **PR → revisión y merge humanos, siempre.** El diff del maintainer nunca se
   auto-aprueba; su trabajo toca las herramientas con las que se juzga a los demás
   (ADR-007).
5. **Tras el merge**, en el harness:
   - `bash scripts/sync-adapters.sh` si cambiaron roles, skills o modelos (regenera
     `.github/agents/`, `.claude/`, `.gemini/`, `.codex/` desde `models.yaml`).
   - `python scripts/validate_harness.py` debe terminar en **COHERENTE**.
6. Toda aprobación la escribe el humano con su propia mano (regla D8): en el mantenimiento
   del harness la aprobación es la **revisión y el merge del PR** en la plataforma —
   ningún agente la redacta ni la ejecuta por ti.

---

## 5. La regla crítica: nunca desde una feature fallida

**Prohibido invocar al `harness-maintainer` desde el contexto de una feature fallida.**

Si el gate de una feature falla, la tentación es llamar al maintainer para "ajustar" el
gate o las herramientas hasta que pase. Eso es dejar al imputado editar a su juez
(R4/R6/R7): el gate es el único control objetivo del ciclo, y aflojarlo bajo presión de
un fallo destruye su valor.

Lo correcto cuando una feature falla:

1. La falla se documenta en `verify.md` (causa raíz, evidencia) y la tarea vuelve al
   `sdd-developer` — o se escala al humano si el criterio es ambiguo.
2. Si la falla **revela** un defecto real del harness (p. ej. el gate no sabe evaluar un
   stack), se registra como pendiente en `docs/pendientes.md`.
3. El arreglo del harness entra después, por su **propio flujo** (§3): conversación nueva,
   rama propia, PR con revisión humana — nunca como parche en caliente dentro de la
   feature que falló.

---

## 6. Propagación: cómo llega el cambio a los componentes

El maintainer cambia el **molde**; los componentes no se actualizan solos.

1. Todo cambio que afecte a lo que reciben las instancias (ley, gate, roles, plantillas)
   sube la versión en `.harness/harness.version` según la política semver (ADR-004):
   regla o gate → **major**; rol/skill/política → **minor**; configuración → **patch**.
2. Los componentes detectan la nueva versión con
   `python scripts/instantiate_harness.py --check <componente>` (avisa si la instancia va
   por detrás, ADR-019).
3. La actualización del componente es una **re-instanciación**, con su propio commit y PR
   en el componente. El procedimiento completo — qué se regenera y qué no se toca — está
   en la guía de componentes, sección «Caso re-instanciación»
   ([flujo-componentes.md §5](./flujo-componentes.md)).

---

## Referencias

- `AGENTS.md` — ley (R4, R6, R7; §7 gates; §9 cambios a la ley)
- ADR-004 (versión única del harness) · ADR-007 (rol harness-maintainer) ·
  ADR-016 (conversación nueva) · ADR-017 (el maintainer amplía el gate, no lo vacía) ·
  ADR-019 (instanciador y `--check`) · ADR-022 (agentes solo en el harness)
- `.agents/policies/permissions.yaml` — permisos deny-first vigentes
- `docs/pendientes.md` §7b — reglas operativas permanentes (rama + PR siempre)
- [`flujo-componentes.md`](./flujo-componentes.md) — la guía hermana
