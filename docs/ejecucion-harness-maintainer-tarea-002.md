# Ejecución del harness-maintainer — tarea 002 (registro central de componentes)

> **Para quién**: el humano responsable del harness y cualquier agente que quiera ver un caso
> real, ya cerrado, de ejecución del rol `harness-maintainer` sobre una tarea del harness.
> **Propósito**: narrar de principio a fin la ejecución de la tarea 002 de
> `perfiles-por-componente` — precondiciones, prompt, validaciones, commit, revisión humana,
> merge y verificación posterior — con la evidencia que está en disco.
> **Fecha de verificación en disco**: 2026-12-29.

Esta es una guía de **caso real**, no normativa. La norma operativa sigue en
[`flujo-mantenimiento-harness.md`](./flujo-mantenimiento-harness.md) y en
[`AGENTS.md`](../AGENTS.md).

---

## 1. Para quién y propósito

La tarea 002 de la feature `perfiles-por-componente` es un ejemplo útil porque reúne las
características de un mantenimiento de harness bien hecho:

- toca `.harness/`, un archivo de la maquinaria del molde (R4), así que la ejecuta
  `harness-maintainer` y no `sdd-developer`;
- nace de una feature del harness ya especificada y aprobada en G2;
- es una tarea atómica, pequeña y verificable por comando (R2, R5);
- el agente deja un único commit local y el humano revisa, publica, abre el PR y mergea
  (R3).

La secuencia completa es reproducible con los comandos de este documento.

---

## 2. Ficha de la ejecución

| Campo | Valor |
| :--- | :--- |
| **Feature** | `perfiles-por-componente` |
| **Tarea** | [002 — Crear el registro central de componentes](../.spec/perfiles-por-componente/tasks/002-registro-central-componentes.md) |
| **Rol ejecutor** | `harness-maintainer` (escribe en `.harness/`, R4) |
| **Rama** | `chore/generacion-instructions-componentes` |
| **Commit de la tarea** | `132d758` — `chore: registrar los componentes del workspace en .harness/components.yaml` |
| **PR** | #11 |
| **Merge** | `0bcae02` (merge commit del PR #11) |
| **Archivo** | [`.harness/components.yaml`](../.harness/components.yaml) (nuevo, **+12 líneas**) |

---

## 3. Precondiciones verificadas

Antes de implementar, el agente comprobó en disco:

- **Plan aprobado (gate G2)**: [`.spec/perfiles-por-componente/design.md`](../.spec/perfiles-por-componente/design.md)
  está en estado `aprobado` y contiene la línea
  `Aprobado por: Juan Moreno — 2026-12-10 (gate G2: design.md + tasks/)`.
- **Decisión arquitectónica aceptada**: [ADR-024](../.spec/_harness/ADR/024-resolucion-de-rutas-por-componente.md)
  está en estado `aceptada` (paso de `propuesta` a `aceptada` en el PR #12, merge `9f088be`).
- **Base limpia**: la rama `main` local estaba sincronizada con `origin/main` antes de crear
  la rama de trabajo.

---

## 4. Prompt literal utilizado por el humano

El humano partió de la tarea en disco y añadió las instrucciones operativas de rama, commit,
validación y publicación. La parte normativa del prompt es la transcripción literal de la
tarea:

```markdown
## Objetivo

Declarar en `.harness/components.yaml` qué componentes existen, en qué carpeta y con qué perfil.

## Archivos

- `.harness/components.yaml` (crear)

## Criterio de aceptación

- [ ] **REG-1**: el archivo existe y es YAML parseable con el parser del harness
      Verificación: `python -c "import sys;sys.path.insert(0,'scripts');import harness_yaml;print(harness_yaml.load('.harness/components.yaml')['version'])"` → imprime la versión, exit 0
- [ ] **REG-2**: declara los dos componentes reales del workspace
      Verificación: el YAML contiene `name: backend` → `path: backend` → `profile: laravel-php`; y `name: frontend` → `path: frontend` → `profile: vue3-vite`
- [ ] **REG-3**: `profiles/**` no cambia
      Verificación: `git status --short -- profiles/` → sin cambios
- [ ] **REG-4**: el validador sigue COHERENTE
      Verificación: `python scripts/validate_harness.py` → exit 0, `COHERENTE`

## Notas de implementación

- Copiar el esquema y los comentarios de `design.md` §3.1 tal cual: el archivo debe ser
  autoexplicativo para quien añada un componente en el futuro.
- Rutas **relativas a la raíz del workspace**, con `/` siempre, sin `..`.
- Commit con trailer `Rol: harness-maintainer`.
```

Y la instrucción operativa que lo acompaña:

```text
Rama chore/generacion-instructions-componentes desde main.
Un commit con trailer "Rol: harness-maintainer".
Valida con python scripts/validate_harness.py y bash scripts/sync-adapters.sh --check.
NO publiques: deja el commit en local y entrégame el diff.
```

---

## 5. Ejecución del agente, paso a paso

### 5.1 Arranque en frío

El agente leyó `AGENTS.md` completo, [`design.md` §3.1](../.spec/perfiles-por-componente/design.md)
(esquema del registro) y **solo** la tarea 002. No leyó las demás tareas de la feature ni pidió
contexto de conversaciones anteriores (AGENTS.md §6): todo lo necesario estaba en disco.

### 5.2 Precondiciones y rama

Comprobó la aprobación de G2 en `design.md` y el estado de ADR-024, y creó la rama desde
`main`:

```bash
git checkout -b chore/generacion-instructions-componentes main
```

### 5.3 Creación del archivo

Creó `.harness/components.yaml` copiando el esquema y los comentarios de `design.md` §3.1 tal
cual. El archivo quedó con 12 líneas, saltos **LF** y UTF-8 **sin BOM**:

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

### 5.4 Validaciones y salidas reales

Las salidas siguientes son reproducibles hoy en el repositorio con los comandos indicados
(la rama `main` ya contiene el archivo tras el merge del PR #11):

**REG-1 — YAML parseable con el parser del harness**

```text
$ python -c "import sys;sys.path.insert(0,'scripts');import harness_yaml;print(harness_yaml.load('.harness/components.yaml')['version'])"
1.0.0
(exit 0)
```

**REG-2 — dos componentes reales declarados**

- `name: backend` → `path: backend` → `profile: laravel-php`
- `name: frontend` → `path: frontend` → `profile: vue3-vite`

**REG-3 — `profiles/**` sin cambios**

```text
$ git status --short -- profiles/
(sin salida)
```

**REG-4 — el validador sigue COHERENTE**

```text
$ python scripts/validate_harness.py
== Validación del harness ==
  Comprobaciones: 142
  Parser YAML: PyYAML

== COHERENTE ==
(exit 0)
```

En la ejecución de la tarea el contador pasó de **141** comprobaciones antes del commit a
**142** después: el archivo nuevo `.harness/components.yaml` suma una comprobación al escaneo
de `.harness/*.yaml` del validador. El resultado final fue `COHERENTE` con exit 0.

**Adaptadores sincronizados**

```text
$ bash scripts/sync-adapters.sh --check
...
== ADAPTADORES: SINCRONIZADOS ==
(exit 0)
```

El chequeo de sincronización no forma parte de los criterios REG, pero se ejecutó igualmente
para descartar deriva en `.github/agents/`, `.claude/`, `.gemini/` y `.codex/`.

### 5.5 Commit único

El resultado fue un único commit en la rama, con el mensaje de Conventional Commits en
imperativo y el trailer del rol:

```text
$ git show --stat --oneline 132d758
132d758 chore: registrar los componentes del workspace en .harness/components.yaml
 .harness/components.yaml | 12 ++++++++++++
 1 file changed, 12 insertions(+)
```

Cuerpo del commit:

```text
Nuevo registro central de componentes (ADR-024), fuente de verdad de las rutas
que consumira scripts/generate_component_instructions.py. Declara los dos
componentes reales con el esquema de design.md 3.1: backend -> laravel-php y
frontend -> vue3-vite.

Rol: harness-maintainer
```

**Incidencia: BOM de PowerShell 5.1**

En Windows, `Set-Content -Encoding UTF8` de PowerShell 5.1 escribe UTF-8 **con BOM**. Al
preparar con él el mensaje del commit, el BOM quedó al inicio del asunto. Se corrigió en el
mismo bloque con `git commit --amend` usando un archivo escrito con
`[System.IO.File]::WriteAllText` y `UTF8Encoding($false)` (UTF-8 sin BOM). El commit final
`132d758` ya tiene el asunto limpio y el trailer correcto.

### 5.6 Sin publicación

El agente **no** ejecutó `git push` ni abrió PR: dejó el commit en local y entregó el diff al
humano, que es quien publica y mergea (R3, ADR-007).

---

## 6. Ejecución manual del humano

Los pasos de publicación los hizo el humano:

1. Revisó el diff de la tarea:
   `git diff main..HEAD` → únicamente `.harness/components.yaml` (+12 líneas).
2. Publicó la rama:
   `git push -u origin chore/generacion-instructions-componentes`.
3. Abrió y mergeó el **PR #11** en GitHub (merge commit `0bcae02`) y borró la rama remota.
4. Después, abrió y mergeó el **PR #12** (commit `2989140`, merge `9f088be`) para pasar
   ADR-024 de `propuesta` a `aceptada` tras G2.

---

## 7. Verificación posterior al merge (solo lectura)

Para confirmar que el resultado quedó integrado en `origin/main` sin tocar el árbol local:

```bash
git fetch --prune origin
git show origin/main:.harness/components.yaml
```

La salida es el registro completo (`version: "1.0.0"` y los componentes `backend` y
`frontend`). La rama remota ya no existe:

```bash
git ls-remote --heads origin chore/generacion-instructions-componentes
# (sin salida)
```

Y el historial de `main` muestra los merges en orden:

```text
$ git log --oneline -4
9f088be Merge pull request #12 from juanmorenomotta/spec/perfiles-por-componente-adr-024
2989140 spec(perfiles-por-componente): ADR-024 pasa a aceptada tras G2
0bcae02 Merge pull request #11 from juanmorenomotta/chore/generacion-instructions-componentes
132d758 chore: registrar los componentes del workspace en .harness/components.yaml
```

---

## 8. Lecciones operativas

- **BOM de PowerShell 5.1**: `Set-Content -Encoding UTF8` añade BOM. Para escribir texto que
  vaya a Git, usar `[System.IO.File]::WriteAllText` con `UTF8Encoding($false)` o `git commit -m`.
  Un BOM en el asunto de un commit es invisible al leerlo en pantalla, pero contamina el
  historial.
- **`sync-adapters.sh --check` tarda ~30–60 s en Windows** (invoca Bash/WSL y recorre los
  adaptadores). No es un fallo ni un cuelgue: esperar a que termine antes de darlo por fallido.
- **Un commit por tarea (R2)**: el commit de la tarea toca un solo archivo y su mensaje
  referencia la tarea. Si hace falta corregir algo del mismo bloque, se usa
  `git commit --amend`, no un commit extra.
- **Push, PR y merge son siempre del humano (R3)**: el agente entrega el diff local; nunca
  publica ni aprueba su propio gate.
- **La tarea 002 deja la validación del registro para la 003** (fuera de alcance): aquí solo
  se crea el dato y se comprueba que el validador existente sigue COHERENTE.

---

## 9. Referencias

- [`AGENTS.md`](../AGENTS.md) — ley del repositorio; R2 (una tarea = un commit), R3 (nunca
  auto-merge), R4 (el maintainer escribe la maquinaria), R5 (criterios verificables)
- [`.spec/perfiles-por-componente/design.md`](../.spec/perfiles-por-componente/design.md) §3.1 —
  esquema y contrato del registro
- [`.spec/perfiles-por-componente/tasks/002-registro-central-componentes.md`](../.spec/perfiles-por-componente/tasks/002-registro-central-componentes.md)
  — tarea ejecutada
- [ADR-024](../.spec/_harness/ADR/024-resolucion-de-rutas-por-componente.md) — registro central
  y salida generada
- [PR #11](https://github.com/juanmorenomotta/ai-harness-architecture/pull/11) — registro de
  componentes (merge `0bcae02`)
- [PR #12](https://github.com/juanmorenomotta/ai-harness-architecture/pull/12) — ADR-024 a
  aceptada (merge `9f088be`)
- [`flujo-mantenimiento-harness.md`](./flujo-mantenimiento-harness.md) — guía operativa del
  mantenimiento del harness
