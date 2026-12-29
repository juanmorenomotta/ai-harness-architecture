# Design — perfiles por componente

- **Feature**: `perfiles-por-componente`
- **Autor**: sdd-tech-lead
- **Fecha**: 2026-12-10
- **Estado**: `aprobado`
- **Aprobado por**: Juan Moreno — 2026-12-10 (gate G2: design.md + tasks/)

---

## 1. Contexto y restricciones heredadas

El perfil de tecnología es **agnóstico del workspace**; el nombre de la carpeta de un componente
es un **dato de la instalación**. El mecanismo del editor obliga a que el `applyTo` sea un glob
literal evaluado contra la raíz del workspace, y descubre únicamente archivos
`*.instructions.md`. Por tanto, entre un perfil con token y una regla activa hay **un paso de
resolución** que hoy no existe.

Restricciones que el diseño no puede negociar (vienen de `scope.md` §7):

| # | Restricción | Consecuencia en el diseño |
| :--- | :--- | :--- |
| C1 | Ningún nombre de componente bajo `profiles/**` | Los perfiles siguen siendo plantillas con token |
| C2 | El harness no escribe fuera de su árbol | La salida vive en `ai-harness-architecture/` |
| C3 | La salida no puede ser `profiles/**` (por C1, los generados contienen nombres) | Salida en `.github/instructions/` (decidido, S4.1) |
| C4 | ADR-023 es inmutable | Se sucede con ADR-024; ADR-023 recibe solo la nota de reemplazo |
| C5 | `AGENTS.md` y `.github/workflows/**` son solo humanos | Ninguna tarea los toca |

Decisiones ya tomadas por el humano y **no reabribles**:

- **S4.1**: carpeta de salida `ai-harness-architecture/.github/instructions/`.
- **S3**: un componente es una carpeta del clonado dentro del workspace; puede estar anidada
  (`services/parking`) y el diseño **no asume** la presencia de `.git`.

---

## 2. Arquitectura propuesta

Tres piezas y un artefacto derivado. El registro es **dato**; el generador es **código**; los
archivos de instrucciones son **salida determinista** y se versionan.

```mermaid
flowchart LR
    subgraph Fuente["Fuente de verdad (versionada)"]
        REG[".harness/components.yaml<br/>registro de componentes"]
        PROF["profiles/&lt;stack&gt;/<br/>plantillas con token &lt;componente&gt;"]
    end

    subgraph Motor["Motor (harness-maintainer)"]
        GEN["scripts/generate_component_instructions.py<br/>--check por defecto · --write explícito"]
        VAL["scripts/validate_harness.py<br/>check_component_instructions_synced"]
    end

    subgraph Salida["Salida derivada (versionada, NO EDITAR A MANO)"]
        OUT[".github/instructions/<br/>&lt;nombre&gt;.instructions.md<br/>&lt;nombre&gt;-testing.instructions.md"]
    end

    CON["Consumo (VS Code)"]
    SET["templates/workspace/.vscode/settings.json<br/>chat.instructionsFilesLocations"]

    REG --> GEN
    PROF --> GEN
    GEN -- "--write" --> OUT
    GEN -- "plan en memoria" --> VAL
    OUT --> VAL
    OUT --> CON
    SET --> CON
    VAL -- "exit 1 si desincronizado" --> HUM["Humano (PR)"]
```

**Flujo de una instalación nueva (2 acciones, como pide la métrica de §8 del scope):**

1. Añadir una entrada a `.harness/components.yaml`.
2. `python scripts/generate_component_instructions.py --write`.

**Flujo de verificación (sin escribir):** el validador recalcula el plan en memoria y lo compara
byte a byte con el disco. Cualquier diferencia → `exit 1`.

### 2.1 Por qué registro central y no configuración por perfil

El dato que hay que resolver es **la ruta de un componente**, y esa ruta no depende del stack: dos
componentes Laravel pueden vivir en `backend/` y `services/parking/`. Ponerlo en el perfil obligaría
a que un perfil contuviera nombres de componentes, que es exactamente lo que C1 prohíbe, o a que el
mismo perfil se duplicara por componente (la alternativa O3, descartada en §5).

Además `permissions.yaml` **ya** centraliza las rutas de componente (`backend/**`, `frontend/**`).
Un segundo origen para el mismo dato es el patrón de divergencia que el repo documenta siete veces.
El registro central deja un solo lugar donde leer «qué componentes existen».

### 2.2 Qué NO cambia

- `profiles/**` **no** se toca: sigue siendo plantilla con token.
- El componente (`backend/`, `frontend/`) **no** recibe nada: ni archivos, ni `.spec/`, ni agentes.
- `AGENTS.md`, `.github/workflows/**`, `.harness/models.yaml` y los adaptadores de agente no cambian.

---

## 3. Interfaces

### 3.1 Registro — `.harness/components.yaml`

```yaml
# Registro de componentes del workspace (ADR-024). Fuente de verdad de las rutas.
# Lo consume scripts/generate_component_instructions.py. Versionado: sí.
version: "1.0.0"

components:
  - name: backend              # identificador único, kebab-case
    path: backend              # carpeta relativa a la raíz del workspace
    profile: laravel-php       # carpeta bajo profiles/

  - name: frontend
    path: frontend
    profile: vue3-vite
```

**Contrato de validación** (toda violación → `exit 1` con el componente nombrado):

| Regla | Mensaje esperado |
| :--- | :--- |
| `name` no vacío, kebab-case `^[a-z0-9]+(-[a-z0-9]+)*$` | `componente '<name>': name invalido` |
| `name` único | `componente '<name>': name duplicado` |
| `path` relativo, sin `..`, sin unidad ni ruta absoluta, con `/` | `componente '<name>': path invalido (<path>)` |
| `path` único (comparación sin distinguir mayúsculas) | `componente '<name>': path duplicado (<path>)` |
| `path` existe y es **carpeta** en la raíz del workspace | `componente '<name>': no existe la carpeta <path>` |
| `profile` existe bajo `profiles/` | `componente '<name>': perfil inexistente (<profile>)` |
| El perfil tiene al menos un `*.instructions.md` | `perfil '<profile>': sin plantillas *.instructions.md` |

Si el registro no existe → `exit 2` (bloqueo), con mensaje accionable. Un registro vacío
(`components: []`) es válido y produce una salida vacía: no es un error.

### 3.2 Generador — `scripts/generate_component_instructions.py`

```
python scripts/generate_component_instructions.py            # equivale a --check
python scripts/generate_component_instructions.py --check    # no escribe; exit 1 si hay deriva
python scripts/generate_component_instructions.py --write    # escribe/actualiza la salida
```

| Código | Significado |
| :--- | :--- |
| `0` | Sincronizado (`--check`) o escrito correctamente (`--write`) |
| `1` | Deriva detectada, registro inválido o token sin resolver |
| `2` | Bloqueo de entorno: falta el registro o falta un directorio base |

**Modo por defecto `--check`, escritura solo con `--write` explícito.** Es la mitigación del
riesgo R1 de §6: un script que escribe por defecto, invocado por error, modifica el árbol.

Funciones (puras donde sea posible, para poder probarlas sin efectos):

```python
@dataclass(frozen=True)
class Component:
    name: str
    path: str
    profile: str

def load_registry(path: Path) -> list[Component]: ...
def validate_registry(components, workspace_root, profiles_root) -> list[str]: ...
def render_instructions(source_text: str, component_path: str) -> str: ...
def plan_outputs(components, profiles_root, out_dir) -> dict[Path, str]: ...
def diff_outputs(plan: dict[Path, str], out_dir: Path) -> list[str]: ...
def write_outputs(plan: dict[Path, str]) -> None: ...
```

**Nomenclatura de salida** (deriva del nombre del archivo fuente y del componente, nunca del stack
solo, para que dos componentes del mismo perfil no colisionen):

| Fuente en `profiles/<stack>/` | Salida en `.github/instructions/` |
| :--- | :--- |
| `<profile>.instructions.md` | `<name>.instructions.md` |
| `<otro>.instructions.md` | `<name>-<otro>.instructions.md` |

Ejemplo real con dos componentes del mismo perfil:

```
profiles/laravel-php/laravel-php.instructions.md  →  backend.instructions.md
profiles/laravel-php/testing.instructions.md      →  backend-testing.instructions.md
profiles/laravel-php/laravel-php.instructions.md  →  parking-api.instructions.md
profiles/laravel-php/testing.instructions.md      →  parking-api-testing.instructions.md
```

**Renderizado**: sustituye **todas** las apariciones del token `<componente>` (frontmatter y
cuerpo) por el `path` del componente. Si tras sustituir queda alguna aparición de `<componente>`
→ `exit 1` (`token sin resolver`), en lugar de emitir un `applyTo` que nunca casará.

**Determinismo** (AC-4): orden por `(name, filename)`; saltos LF; UTF-8 sin BOM; cabecera fija sin
fecha ni ruta absoluta; ninguna dependencia de la hora, del orden del sistema de archivos ni de la
red. Dos ejecuciones producen bytes idénticos.

**Cabecera de cada generado** (primera línea tras el frontmatter):

```markdown
<!-- GENERADO por scripts/generate_component_instructions.py — NO EDITAR A MANO.
     Fuente: profiles/laravel-php/laravel-php.instructions.md + .harness/components.yaml
     Para cambiarlo: edita la plantilla o el registro y ejecuta --write. -->
```

### 3.3 Validador — check nuevo

`scripts/validate_harness.py` gana una comprobación:

```python
def check_component_instructions_synced(report: Report) -> None:
    """AC-6: la salida derivada del registro está al día (mismo patrón que --check)."""
```

Comportamiento:

- Importa el generador desde `scripts/` (el validador ya hace `sys.path.insert` para `harness_yaml`).
- Recalcula el plan en memoria; **no** escribe.
- `plan` vs disco: falta un archivo, sobra un archivo, o el contenido difiere → `report.error(...)`
  con el archivo y la causa.
- Registro ausente → `report.warn(...)`, no error: un harness recién instanciado puede aún no
  tener componentes, y AC-7 exige que el validador siga COHERENTE.
- Suma al menos 1 comprobación en cada caso (AC-7: «mismo número o más»).

### 3.4 Plantilla del workspace

`templates/workspace/.vscode/settings.json`:

```diff
   "chat.instructionsFilesLocations": {
-    "ai-harness-architecture/profiles/laravel-php": true,
-    "ai-harness-architecture/profiles/vue3-vite": true
+    "ai-harness-architecture/.github/instructions": true
   }
```

Los perfiles dejan de estar en la lista **a propósito**: se descubrirían pero nunca aplicarían
(tienen el token), y una entrada «descubierta y silenciosamente inerte» es peor que su ausencia.
El perfil sigue siendo legible para humanos y sigue siendo la fuente de la plantilla.

Una tarea del workspace que ejecute `--check` queda **fuera de alcance** (§9): no la pide ningún
criterio del scope y R8 prohíbe ampliar el alcance sin spec.

---

## 4. Modelo de datos

No hay base de datos. El «modelo» es el registro y su derivación:

```
Component (name, path, profile)         1 ── N  OutputFile (path, source, content)
Registro .harness/components.yaml      ──→   .github/instructions/*.instructions.md
```

Invariantes:

| # | Invariante | Se comprueba en |
| :--- | :--- | :--- |
| I1 | `name` único y `path` único | `validate_registry` (AC-5) |
| I2 | La salida es función pura de (registro, plantillas) | `plan_outputs` (AC-4) |
| I3 | Ningún generado contiene el token `<componente>` | `render_instructions` (AC-1) |
| I4 | Ningún nombre de componente aparece bajo `profiles/**` | auditoría de alcance (AC-3) |
| I5 | La salida en disco es igual al plan | `check_component_instructions_synced` (AC-6) |

---

## 5. Alternativas descartadas

| Alternativa | Pros | Contras | Por qué se descarta |
| :--- | :--- | :--- | :--- |
| **A. Configuración por perfil** (`profiles/<stack>/components.yaml`) | Un archivo por stack; añadir un componente Laravel toca un solo archivo «del stack» | La ruta no es propiedad del stack; «¿qué componentes hay?» exige recorrer N carpetas; cambiar el stack de un componente mueve su entrada de archivo | El dato es de la instalación, no del perfil. Y crearía un segundo origen de rutas frente a `permissions.yaml` |
| **B. Globs por tecnología** (`**/*.php`, `**/*.vue`) sin generación | Cero herramienta; se activa hoy | Casa `vendor/` y `node_modules/`; dos frameworks PHP distintos se contaminan; imposible distinguir dos componentes del mismo stack | Fallan AC-2 y AC-3 por construcción |
| **C. Copiar el perfil a cada componente** | Detección nativa, sin VS Code settings | N copias que divergen en silencio; viola ADR-022 y ADR-023 | Es el patrón que el harness eliminó dos veces |
| **D. Registrar los componentes en `harness.config.json`** | Ya es configuración del harness | Mezcla identidad del molde con inventario de la instalación; un componente nuevo obligaría a tocar el archivo que es `protected_paths` de todos los roles | Acopla datos de instalación a un archivo protegido y versionado por el molde |
| **E. Generar también los permisos por componente** | Un solo origen para todo | Doble alcance en una feature; `permissions.yaml` ya se edita por PR humana y con plantilla | Se registra como trabajo futuro (fuera de alcance, §9) |
| **F. La elegida: registro central + generador `--check`/`--write`** | Un origen; determinista; verificable; mismo patrón que `sync-adapters.sh` | Añade un script y un check que mantener | — |

---

## 6. Riesgos técnicos y mitigación

| # | Riesgo | Probabilidad | Impacto | Mitigación |
| :--- | :--- | :--- | :--- | :--- |
| **R1** | **`execute` no está limitado por `writable_paths`.** Si el generador escribe por defecto, cualquier rol con `execute` puede modificar rutas protegidas a través de él | Media | Alto | `--check` por defecto y escritura solo con `--write`; la tarea del workspace invoca `--check`; el generador **nunca** escribe fuera de `.github/instructions/` (ruta fija, sin parámetro) |
| **R2** | El editor ignora una carpeta ausente en silencio: la generación puede «funcionar» y no aplicar nada | Media | Medio | AC-8 como observación humana obligatoria en *Chat: Open Customizations → Instructions*; AC-9 con *Agent Debug Logs* |
| **R3** | Deriva silenciosa: alguien edita un generado a mano | Alta | Medio | Generados versionados + check en el validador (AC-6) + cabecera «NO EDITAR A MANO» |
| **R4** | CRLF en Windows rompe la comparación determinista | Media | Bajo | Escritura con `newline=""` y LF explícito; el repo tiene CRLF documentado como trampa |
| **R5** | Un componente apunta a una carpeta que no existe (typo, clon ausente) y las reglas no aplican | Media | Medio | `validate_registry` falla con el nombre del componente (AC-5) |
| **R6** | El registro crece con entradas muertas y nadie lo nota | Baja | Bajo | La validación de `path` existente convierte una entrada muerta en fallo visible |
| **R7** | Los generados y las plantillas divergen porque se edita el generado | Media | Medio | El check compara contenido, no solo existencia; y la cabecera indica el origen |

---

## 7. Estrategia de test

El harness **no tiene suite de tests** (`init.sh` reporta `tests: no aplica`). La verificación es,
como en las features anteriores del harness, **por comando y fixture**, y eso es coherente con R5.

| Nivel | Qué se prueba | Cómo |
| :--- | :--- | :--- |
| **Unitario (función pura)** | `render_instructions` sustituye todas las apariciones y detecta token residual | Ejecución del generador sobre una plantilla temporal con dos tokens → salida sin `<componente>`; plantilla con token imposible → `exit 1` |
| **Contrato del registro** | Las 7 reglas de §3.1 | Fixtures temporales: name duplicado, path duplicado, path inexistente, perfil inexistente, path absoluto |
| **Determinismo** | AC-4 | `--write` dos veces y comparar hashes SHA256 de la salida |
| **Integración (check)** | AC-6 | Editar un generado a mano → `validate_harness.py` `exit 1` → revertir → `exit 0` |
| **No regresión** | AC-7 | `validate_harness.py` antes y después: `COHERENTE` y `Comprobaciones` ≥ base (140 hoy) |
| **Humano (binario)** | AC-8, AC-9 | *Chat: Open Customizations → Instructions* y *Agent Debug Logs*, con captura |

Cada fixture se ejecuta y se **revierte**; ningún fixture queda en el árbol (mismo criterio que la
prueba negativa de `check_commits_declare_role`).

---

## 8. Ejecución por rol (frontera de permisos)

Esta feature es del harness, y varias tareas tocan la maquinaria. Por la regla de frontera de
[`docs/flujo-mantenimiento-harness.md` §2](../../docs/flujo-mantenimiento-harness.md):

> si una task del modo A necesita tocar la maquinaria (`scripts/`, `.harness/`, `.agents/`,
> `init.sh`, `harness.config.json`), el `sdd-developer` **no puede** — sus permisos no lo cubren.
> Esa task la ejecuta el `harness-maintainer` dentro de la misma feature, o se mueve a un PR de
> harness separado.

| Tarea | Ejecutor | Rama | Por qué |
| :--- | :--- | :--- | :--- |
| 001 | `harness-maintainer` | `chore/<slug>` | `.agents/policies/permissions.yaml` |
| 002 | `harness-maintainer` | `chore/<slug>` | `.harness/components.yaml` (nuevo registro) |
| 003 | `harness-maintainer` | `chore/<slug>` | `scripts/` |
| 004 | `harness-maintainer` | `chore/<slug>` | `.github/instructions/**` (salida generada) |
| 005 | `harness-maintainer` | `chore/<slug>` | `scripts/validate_harness.py` |
| 006 | `harness-maintainer` | `chore/<slug>` | `templates/workspace/.vscode/**` |
| 007 | `sdd-developer` | `task/<slug>/007` | `docs/`, `README.md` |

**Nota para G2**: esto significa que la implementación de esta feature se ejecuta con **dos roles**
y **siete PRs** (uno por tarea, R2). El aprobador del gate debe confirmarlo; la alternativa —una
sola rama con todo— rompería R2 y la frontera de permisos.

Ninguna tarea toca `AGENTS.md` ni `.github/workflows/**`: eso queda para PR humana, fuera del plan.

---

## 9. Fuera de alcance (registrado, no implementado)

- Generar los fragmentos de `profiles/<stack>/permissions.yaml` desde el registro (alternativa E).
  Sería el paso natural siguiente: hoy esas rutas se añaden a mano por PR humana.
- Añadir al `tasks.json` del workspace una tarea que ejecute el generador con `--check`. Útil, pero
  no lo pide ningún AC del scope.
- Acotar la tool `execute` por comando o por ruta (riesgo R1). Es un cambio de gobierno del harness,
  no de esta feature: afecta a los tres roles que hoy tienen `execute`.
- Migrar los prompts legacy o la `docs/` del proyecto.
- Añadir runner de pruebas al harness: la verificación sigue siendo por comando y fixture.

---

## 10. Trazabilidad

| AC del scope | Dónde se satisface |
| :--- | :--- |
| AC-1 | Tarea 004 (salida con `applyTo` literal) + 003 (renderizado) |
| AC-2 | Tarea 004 (dos componentes del mismo perfil, con fixture) |
| AC-3 | Tarea 004 (auditoría de `profiles/**`) |
| AC-4 | Tarea 004 (determinismo) |
| AC-5 | Tarea 003 (validación del registro) |
| AC-6 | Tarea 005 (check en el validador) |
| AC-7 | Tarea 005 (no regresión del recuento) |
| AC-8 | Tarea 006 (plantilla apuntando a la salida; verificación humana en el editor) |
| AC-9 | Tarea 004 (verificación humana con Agent Debug Logs) |
| AC-10 | ADR-024 (entregado en esta fase) + tarea 007 (documentación y cierre del pendiente 17) |
