# scope.md — guias-flujo-trabajo

## Feature

`guias-flujo-trabajo` — guías operativas de flujo de trabajo con los agentes del harness.

## Intención

El harness define roles, gates y políticas, pero hoy **no existe un documento operativo**
que responda, con ejemplos concretos, a la pregunta del día a día: *«¿qué agente lanzo
ahora, con qué prompt, y qué hago con su salida?»*. Sin esa guía, cada sesión improvisa
la secuencia — y la improvisación es exactamente lo que el harness existe para eliminar.

Esta feature produce **dos guías** en el harness (reutilizables por cualquier proyecto):

1. `docs/flujo-componentes.md` — cómo se desarrolla/mantiene un componente (backend,
   frontend, o futuros) usando los agentes del harness desde la raíz del workspace.
2. `docs/flujo-mantenimiento-harness.md` — cómo se mantiene el propio harness con el rol
   `harness-maintainer`, incluidas sus restricciones (ADR-007, ADR-017).

## Decisiones del responsable (ya tomadas, 2026-12-05)

| # | Decisión |
| :--- | :--- |
| D1 | Las guías viven **en el harness** (`docs/`), no en el proyecto — son reutilizables |
| D2 | Se producen como **feature SDD completa** (dogfooding de la regla §7b) |
| D3 | Casos a documentar además del flujo principal: **feature cross-componente** (ejemplo QR público backend+frontend con contrato), **re-instanciación** de un componente tras subir la versión del harness, **agregar un componente nuevo** al workspace (ej. futuro FastAPI), y **qué hacer cuando un gate falla o un agente devuelve BLOQUEO** |
| D5 | Cada guía abre con una sección **«¿En qué estoy trabajando?»**: tabla de decisión harness vs componente (carpeta abierta, rama creada, `.spec/` destino, permisos aplicables) |
| D6 | Cada ejemplo de prompt declara explícitamente el **ámbito**: `componente backend` / `del harness` |
| D7 | La guía de componentes incluye **«Errores comunes de ámbito»**: lanzar un agente sin indicar componente, abrir VS Code en la carpeta equivocada, escribir en el `.spec/` incorrecto |
| D8 | **Las aprobaciones de gates (G1, G2, G3) las escribe el humano con su propia mano** en el artefacto correspondiente (`scope.md`, `design.md`, PR). Ningún agente escribe la línea `Aprobado por:` por él, ni siquiera por instrucción en el chat — un agente que redacta la aprobación es una evidencia fabricable (§7: un agente nunca aprueba su propio gate) |

## Alcance

### Guía 1 — `docs/flujo-componentes.md`

1. **Flujo de feature nueva** (ciclo SDD completo): sdd-init → G1 → sdd-tech-lead → G2 →
   sdd-developer (1 task = 1 commit) → sdd-verifier → (opcional sdd-security-reviewer) →
   G3. Con el prompt exacto de ejemplo para cada fase y el artefacto que produce.
2. **Flujo de mantenimiento/bugfix**: rama `fix/<slug>`, cuándo aplica y cuándo en cambio
   exige spec (R8: si el alcance crece, no es fix).
3. **Caso cross-componente**: ejemplo QR público — una especificación de negocio, fan-out
   humano a backend (validación del QR, estado, respuesta) y frontend (mostrar respuesta),
   dos conversaciones nuevas, mismo slug, contrato como frontera (ADR-013).
4. **Caso re-instanciación**: cuándo y cómo actualizar un componente a una versión nueva
   del harness (señal de `--check`, qué se regenera, qué no se toca: `.spec/` propio).
5. **Caso componente nuevo**: instanciar → PR humana de permisos (perfil de stack,
   ADR-023) → primera feature.
6. **Manejo de fallos**: gate FAIL (no se arregla el gate, R6/R7), agente devuelve
   `BLOQUEO:` (formato §6 de AGENTS.md, escalar al humano), verify.md = FAIL (vuelve al
   Developer).

### Guía 2 — `docs/flujo-mantenimiento-harness.md`

1. Qué mantiene el `harness-maintainer` (scripts, .harness, .agents, init.sh,
   harness.config.json) y qué jamás toca (AGENTS.md, .github/workflows — solo humanos).
2. Flujo: conversación nueva → maintainer en rama → PR → merge humano obligatorio →
   `sync-adapters.sh` + `validate_harness.py` tras el merge.
3. La regla crítica: **nunca se invoca al maintainer desde el contexto de una feature
   fallida** (R4/R6/R7 — el developer no edita a su juez); la desviación se registra en
   verify.md y se escala.
4. Cómo llega el cambio a los componentes: bump de `.harness/harness.version` +
   re-instanciación (enlace con la Guía 1, caso 4).

### Ambas guías

- **Sección de apertura «¿En qué estoy trabajando?»**: tabla de decisión para que el
  humano sepa, antes de lanzar un agente, si su trabajo es sobre el harness o sobre un
  componente — con las señales verificables (carpeta abierta en VS Code, rama creada,
  `.spec/` de destino según `permissions.yaml`, prefijo del prompt).
- Ejemplos con prompts literales copiables **que declaran el ámbito** (`componente
  backend`, `del harness`) y salidas esperadas.
- Referencias a los ADR que justifican cada paso (012, 013, 016, 020, 021, 022, 023, 007,
  017).
- Actualización de `docs/inicio-harness-sdd.md` o README con enlaces a las dos guías.

## No-objetivos

- No se crean agentes, skills ni roles nuevos (las guías documentan lo existente).
- No se modifica `AGENTS.md`, `.agents/`, `.harness/` ni scripts (si la redacción revela
  un cambio necesario en ellos, se registra como pendiente — no se hace en esta feature).
- No se documenta tooling futuro (CAO, MCP de Jira, SpecRover): las guías describen el
  flujo **vigente**, no aspiraciones.
- No se reinstancian componentes reales ni se migra la documentación vieja de cochera
  (features aparte).

## Criterios de aceptación (verificables)

| # | Criterio | Verificación |
| :--- | :--- | :--- |
| CA-1 | Existe `docs/flujo-componentes.md` con los 6 contenidos del alcance (feature, bugfix, cross, re-instanciación, componente nuevo, fallos) | Secciones presentes (grep de encabezados) |
| CA-2 | Existe `docs/flujo-mantenimiento-harness.md` con los 4 contenidos del alcance | Secciones presentes |
| CA-3 | Cada fase del flujo de feature incluye: agente, prompt de ejemplo literal y artefacto producido | Inspección: las 4 fases (init/tech-lead/developer/verifier) tienen los 3 elementos |
| CA-4 | El ejemplo cross usa QR público con backend y frontend separados y menciona el contrato | grep: «qr-publico» presente; «contrato» presente |
| CA-5 | La guía de mantenimiento declara explícitamente la prohibición de invocar al maintainer desde una feature fallida | grep de «feature fallida» o equivalente |
| CA-6 | Ambas guías referencian los ADR que justifican cada regla | grep: al menos 6 referencias `ADR-0` por guía |
| CA-7 | README.md o `docs/inicio-harness-sdd.md` enlazan las dos guías nuevas | grep del nombre de archivo en esos documentos |
| CA-8 | `python scripts/validate_harness.py` → COHERENTE (exit 0) | Ejecución real |
| CA-9 | Trabajo en rama `spec/guias-flujo-trabajo` + push; merge humano (regla §7b) | Historia git |
| CA-10 | Cada guía abre con la sección «¿En qué estoy trabajando?» con la tabla harness vs componente (D5) | grep del encabezado en ambas guías |
| CA-11 | Todo prompt de ejemplo declara el ámbito explícitamente (D6) | Inspección: ningún prompt de ejemplo carece de ámbito |

## Riesgos

- **R1**: las guías pueden contradecir sin querer un ADR o la ley. Mitigación: cada regla
  operativa citada lleva su referencia ADR/sección de AGENTS.md, y el verifier comprobará
  coherencia contra esas fuentes.
- **R2**: documentar el flujo vigente puede destapar huecos (p. ej. algo que el flujo
  necesita y el harness no tiene). Mitigación: se registran como pendientes en
  `docs/pendientes.md`; no se resuelven en esta feature.

## Fuente

Conversación con el responsable el 2026-12-05 (decisiones D1–D3; D5–D7 añadidas tras su
observación sobre la ambigüedad de ámbito harness/componente). Fuentes normativas:
`AGENTS.md` (§5, §6, §7), skill `sdd-orchestrator`, ADR-007, ADR-012, ADR-013, ADR-016,
ADR-017, ADR-020, ADR-021, ADR-022, ADR-023, y §7b de `docs/pendientes.md`.

---

Aprobado por: Juan Moreno — 2026-12-05 (gate G1, con D5–D7 incorporadas)
