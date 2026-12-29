# Scope — perfiles por componente

- **Slug**: `perfiles-por-componente`
- **Autor**: sdd-init
- **Fecha**: 2026-12-09
- **Estado**: `aprobado`
- **Aprobado por**: Juan Moreno — 2026-12-09

## 1. Problema

Las reglas de codificación por tecnología del harness **se descubren pero no se aplican**: la
sesión del agente no recibe ninguna. El mecanismo del editor descubre únicamente archivos con
sufijo `*.instructions.md` y evalúa `applyTo` como un glob literal contra la raíz del workspace,
mientras que los perfiles usan el token `<componente>`, que no casa con ningún archivo real
(pendiente 17 de `docs/pendientes.md`, abierto).

La solución ingenua —escribir el nombre de la carpeta en el perfil— es incorrecta: el nombre de
un componente es un dato de la instalación, no del stack. Hoy se llaman `backend` y `frontend`,
pero un mismo stack puede tener **dos componentes en rutas distintas** (dos servicios del mismo
framework), y un perfil compartido no puede nombrar a ninguno.

Importa ahora porque el proyecto perdió sus reglas activas: se eliminó el `.github/` de la raíz
del workspace para tener una sola fuente de verdad, y el harness todavía no las entrega.

## 2. Resultado esperado

Cada componente declarado en la instalación recibe sus reglas de tecnología **desde el harness**,
sin copiar perfiles, sin nombrar componentes dentro de un perfil y sin tocar los componentes.

## 3. Criterios de aceptación

| ID | Criterio | Verificación |
| :--- | :--- | :--- |
| AC-1 | Dado un componente declarado, cuando se ejecuta la generación, entonces existe al menos un archivo `*.instructions.md` cuyo `applyTo` contiene la ruta literal de ese componente | `Select-String -Path <salida>\*.instructions.md -Pattern '<ruta-componente>'` → ≥ 1 coincidencia |
| AC-2 | Dado un workspace con dos componentes del mismo perfil en rutas distintas, cuando se genera, entonces produce dos archivos con `applyTo` distintos entre sí | conteo de archivos = 2 y valores de `applyTo` diferentes |
| AC-3 | Dado los perfiles de tecnología, cuando se busca cada nombre de componente declarado, entonces no aparece en `profiles/**` | `grep -rn "<nombre-componente>/" profiles/` sin coincidencias, repetido por cada componente declarado |
| AC-4 | Dado el mismo origen declarado, cuando se genera dos veces seguidas, entonces el resultado es idéntico byte a byte | `Get-FileHash` antes y después: hashes iguales |
| AC-5 | Dado un componente declarado con una carpeta inexistente o repetida, cuando se genera, entonces el comando falla con exit code distinto de cero y un mensaje que nombra al componente culpable | ejecución con fixture → exit ≠ 0 y el mensaje contiene el nombre |
| AC-6 | Dado un archivo generado editado a mano, cuando corre el validador del harness, entonces falla indicando desincronización | editar el generado → `python scripts/validate_harness.py` exit ≠ 0 → revertir el fixture |
| AC-7 | Dado el harness en su estado de partida, cuando corre el validador sin generar nada nuevo, entonces sigue COHERENTE con el mismo número de comprobaciones o más | exit 0; comparar `Comprobaciones:` con la base |
| AC-8 | Dado el workspace abierto en el editor, cuando se consulta *Chat: Open Customizations → Instructions*, entonces los archivos generados aparecen listados | observación binaria (sí/no), con captura |
| AC-9 | Dado un agente editando un archivo dentro de la ruta de un componente, entonces se aplican las reglas de ese componente y no las de otro | *Agent Debug Logs* → instrucciones incluidas: nombre del generado correcto |
| AC-10 | Dado el cierre de la feature, cuando se consulta el índice de ADR, entonces ADR-024 existe en `.spec/_harness/ADR/` (único lugar de ADR), está indexado y ADR-023 figura como reemplazada por él | `Test-Path .spec/_harness/ADR/024-*.md` + entrada en `.spec/_harness/ADR/README.md` + búsqueda de "reemplazada por" en ADR-023 |

## 4. No-objetivos

- NO se implementa nada en los componentes (`backend/`, `frontend/`): ni código, ni `.spec/`, ni
  `init.sh`.
- NO se reescribe ADR-023 ni el `verify.md` de `perfiles-tecnologia`: se suceden con ADR-024 y una
  nota correctiva, sin falsificar la evidencia histórica.
- NO se añade runner de pruebas a ningún componente: el perfil de pruebas de frontend sigue
  declarando `SKIP` y eso es correcto mientras no exista `npm test`.
- NO se migran los prompts legacy ni la `docs/` del proyecto: son features aparte.
- NO se toca `AGENTS.md` ni `.github/workflows/` (solo humano, R4).
- NO se decide aquí **el mecanismo** de resolución del token (registro central vs configuración por
  perfil): es diseño, va en `design.md` + ADR-024 y pasa por G2.

## 5. Supuestos

| # | Supuesto | ¿Confirmado? | Si es falso… |
| :--- | :--- | :--- | :--- |
| S1 | El editor descubre `*.instructions.md` de forma recursiva en cada carpeta listada en `chat.instructionsFilesLocations` | sí (documentación oficial de VS Code, 2026-12-06) | El mecanismo tendría que ser copia de archivos, no referencia |
| S2 | `applyTo` se evalúa contra la raíz del workspace, no contra la carpeta del archivo de instrucciones | sí (documentación oficial de VS Code, 2026-12-06) | Los globs tendrían que ser relativos a la carpeta del perfil |
| S3 | Un «componente» es la carpeta del clonado de un repositorio en el workspace; puede estar anidada (`services/parking`) y el diseño no asume la presencia de `.git` | sí (responsable, 2026-12-10) | El origen declarado tendría que resolver rutas de repos clonados por separado, no carpetas del workspace |
| S4 | Se podrá ampliar el `writable_paths` del rol que ejecute la generación a la carpeta de salida dentro del harness | sí — salida en `.github/instructions/` (responsable, 2026-12-10) | La generación no podría escribir en el harness sin una decisión humana explícita |
| S5 | El workspace puede contener N componentes que compartan el mismo perfil de tecnología | sí (requisito del responsable, 2026-12-09) | — |

## 6. Preguntas abiertas

- [ ] ¿**Registro central** (un archivo en `.harness/`) o **configuración por perfil** (un archivo
      en `profiles/<stack>/`)? — responsable: humano. Se resuelve en `design.md` + ADR-024, **G2**.
- [ ] ¿**Qué rol** ejecuta la generación: `harness-maintainer` (chore) o `sdd-developer` (tarea)? —
      responsable: humano, en G2.
- [ ] ¿Qué debe ocurrir con un componente que **no declara perfil**: fallar o ignorarlo con aviso? —
      responsable: humano, en G2.
- [ ] ¿Los archivos generados se **versionan** en el harness o se consideran salida? — responsable:
      humano, en G2.

### Detalle de S4 — qué hay que decidir exactamente

La salida de la generación solo puede vivir **dentro del árbol del harness** (ver §7). Las variables
son cuatro, y se decide en G1 solo la primera; las demás son de `design.md`:

| # | Variable | Opciones | Estado hoy |
| :--- | :--- | :--- | :--- |
| S4.1 | **Carpeta de salida** | `ai-harness-architecture/.github/instructions/` (propuesta) · otra dentro del harness | **DECIDIDA** (responsable, 2026-12-10): `.github/instructions/` |
| S4.2 | **Rol con escritura** | `harness-maintainer` (chore) · `sdd-developer` (tarea) | Ningún rol tiene `.github/instructions/**` |
| S4.3 | **Versionado** | Se versiona · se ignora en `.gitignore` | Sin definir |
| S4.4 | **Check de sincronización** | El validador regenera y compara (como `sync-adapters.sh --check`) · no se comprueba | Sin definir |

Contexto verificado para S4.2: hoy el maintainer puede escribir `.github/agents/**` y
`.github/prompts/**`, pero **no** `.github/instructions/**`. Añadir esa ruta es un cambio de una línea
en `permissions.yaml`, equivalente al que ya se hizo para `profiles/` y `templates/`.

## 7. Fuera de discusión (restricciones)

- **Ningún perfil de tecnología puede contener el nombre de un componente.** Decisión del
  responsable (2026-12-09): la ruta pertenece a la instalación, no al stack.
- **ADR-023 no se reescribe.** Cada ADR es inmutable: la decisión nueva se escribe como ADR-024 y el
  023 pasa a `reemplazada por`.
- **`AGENTS.md` y `.github/workflows/**` son solo humanos** (R4). Ningún rol los toca.
- **El harness no escribe fuera de su árbol.** Los componentes y la raíz del workspace no son destino.
- **La salida de la generación vive dentro del harness y fuera de `profiles/`.** Se deriva de dos
  reglas ya fijadas: la raíz del workspace no admite configuración fuera de `.vscode/` (decisión del
  responsable, 2026-12-09), y ningún nombre de componente puede aparecer bajo `profiles/**` (AC-3).
- **Punto de control de publicación.** Un commit local no es una publicación: sin autorización humana
  explícita no hay `git push`.
- **La fuente de verdad es el disco** (R10): el alcance vale cuando está en `scope.md`, no en el chat.

## 8. Métricas de éxito

Añadir un componente que comparte un perfil existente exige **editar un único archivo declarativo y
regenerar** (≤ 2 acciones) y el chat aplica sus reglas sin copiar perfiles. Hoy esa operación no
existe; después de la feature se demuestra con el segundo componente del mismo stack.

## Fuente

Conversación con el responsable el 2026-12-09: eliminación del `.github/` de la raíz del workspace,
aparición del pendiente 17 y decisión de que los nombres de componente no pueden vivir en un perfil
de tecnología. Evidencia de partida: `docs/pendientes.md` (pendiente 17),
`profiles/*/instructions.md` con el token `<componente>`, y la documentación de VS Code sobre
ubicaciones y activación de instrucciones.

