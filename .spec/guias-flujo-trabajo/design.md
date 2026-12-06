# design.md — guias-flujo-trabajo

> Entrada: [scope.md](./scope.md) (aprobado en G1, 2026-12-05, con D5–D7).
> Esta fase fija la estructura de las dos guías y las descompone en tareas atómicas.

## Contexto y restricciones heredadas

- Las guías viven en `docs/` del harness y documentan el flujo **vigente** (D1, no-objetivos).
- No se crean roles ni se toca `AGENTS.md`, `.agents/`, `.harness/` ni scripts (no-objetivos).
- Fuentes normativas ya en disco: `AGENTS.md`, skill `sdd-orchestrator`, ADR-007/012/013/016/017/020/021/022/023, `docs/pendientes.md` §7b, `permissions.yaml` (anclaje de rutas).
- Formato documental del repo: encabezados con `#`, tablas para decisiones, diagramas Mermaid donde aporten (presente en ADRs y README).
- **D8 (regla de gates)**: las aprobaciones G1/G2/G3 las escribe el humano con su propia
  mano en el artefacto correspondiente (`scope.md`, `design.md`, PR) — nunca un agente
  por él. Ambas guías deben mostrar la línea exacta y el lugar donde se escribe.

## Arquitectura del contenido

```mermaid
flowchart TD
    subgraph docs/
        A[flujo-componentes.md] --> C[inicio-harness-sdd.md / README.md]
        B[flujo-mantenimiento-harness.md] --> C
    end
    A -.referencia.-> D[AGENTS.md §5-7, skill sdd-orchestrator]
    B -.referencia.-> E[ADR-007, ADR-017, ADR-019]
    A -.referencia.-> F[ADR-012/013/016/020/021/022/023]
```

### Guía 1 — `docs/flujo-componentes.md` (8 secciones)

| § | Sección | Decisiones/CAs que cubre |
| :--- | :--- | :--- |
| 1 | **¿En qué estoy trabajando?** — tabla de decisión harness vs componente: carpeta abierta, rama, `.spec/` destino, prefijo del prompt | D5, CA-10 |
| 2 | **Flujo de feature nueva** — las 4 fases + 3 gates, cada una con: agente, prompt literal con ámbito, artefacto producido, y quién ejecuta el gate | CA-3, D6 |
| 3 | **Flujo de bugfix** — rama `fix/<slug>`, cuándo aplica y cuándo exige spec (R8) | alcance 2 |
| 4 | **Caso cross-componente: QR público** — fan-out humano: `sdd-init` en backend (validación de QR, estado, respuesta) y en frontend (mostrar respuesta), mismo slug, dos conversaciones nuevas, contrato versionado como frontera (ADR-013) | CA-4, D3 |
| 5 | **Caso re-instanciación** — señal de `--check`, qué se regenera (ley, gate, config) y qué no se toca (`.spec/` propio) | D3 |
| 6 | **Caso componente nuevo** — instanciar → PR humana de permisos con `profiles/<stack>/` → primera feature | D3, ADR-023 |
| 7 | **Manejo de fallos** — gate FAIL (R6/R7), `BLOQUEO:` (§6 AGENTS.md), verify.md FAIL → vuelve al Developer | D3 |
| 8 | **Errores comunes de ámbito** — lanzar agente sin indicar componente, VS Code abierto en la carpeta equivocada, `.spec/` incorrecto | D7 |

### Guía 2 — `docs/flujo-mantenimiento-harness.md` (5 secciones)

| § | Sección | Decisiones/CAs que cubre |
| :--- | :--- | :--- |
| 1 | **¿En qué estoy trabajando?** — misma tabla de decisión, vista desde el mantenimiento del harness | D5, CA-10 |
| 2 | **Qué mantiene el `harness-maintainer`** — writable paths (scripts, .harness, .agents, init.sh, harness.config.json) y qué jamás toca (AGENTS.md, workflows) | alcance G2.1, ADR-007 |
| 3 | **Flujo paso a paso** — conversación nueva → rama → PR → merge humano → `sync-adapters.sh` + `validate_harness.py` | alcance G2.2 |
| 4 | **La regla crítica** — nunca invocar al maintainer desde una feature fallida; la desviación se registra en verify.md y se escala (R4/R6/R7) | CA-5 |
| 5 | **Propagación a componentes** — bump de `.harness/harness.version` + re-instanciación; enlace a Guía 1 §5 | alcance G2.4, ADR-019 |

### Enlaces

`README.md` (sección Workspace) y `docs/inicio-harness-sdd.md` enlazan ambas guías (CA-7).

## Alternativas descartadas

| Alternativa | Por qué se descarta |
| :--- | :--- |
| Una sola guía unificada | Los dos públicos son distintos (quien desarrolla componentes vs quien mantiene el harness); mezclarlos difumina la frontera de ámbito que D5–D7 quieren hacer explícita |
| Guías en el proyecto cochera | Decidido por el responsable (D1): viven en el harness para ser reutilizables |
| Documentar también el flujo con CAO/MCP | No-objetivo del scope: las guías describen lo vigente, no aspiraciones |

## Dependencias nuevas

Ninguna. Las guías son Markdown; no se añaden herramientas ni paquetes (estándar §2.6).

## Riesgos y mitigación

- **R1 (contradicción con ADRs/ley)**: cada regla operativa citada lleva su referencia; el
  Verifier contrastará contra las fuentes. Además, la tabla de ámbito (D5) se deriva
  directamente de `permissions.yaml` (rutas prefijadas) y de ADR-022 — no se inventa.
- **R2 (destapar huecos)**: si la redacción revela algo que el flujo necesita y el harness
  no tiene, se anota en `docs/pendientes.md` y no se resuelve aquí.

## Estrategia de verificación

- CA-1/CA-2/CA-10: grep de encabezados de sección en cada guía.
- CA-3/CA-11: inspección de la tabla de fases (agente + prompt literal + artefacto).
- CA-4/CA-5: greps de «qr-publico», «contrato», «feature fallida».
- CA-6: conteo de referencias `ADR-` por guía (mínimo 6).
- CA-7: grep de los nombres de archivo en README/inicio.
- CA-8: ejecución real de `validate_harness.py`.
- CA-9: historia git de la rama.

## Convención de rama para esta feature

Como en la feature anterior (`perfiles-tecnologia`): el trabajo se hace en la rama de
feature `spec/guias-flujo-trabajo` con **un commit por tarea** (R2 se cumple por commit;
el PR final es uno por feature). No se crean ramas `task/…` separadas porque las tareas
son documentales y secuenciales dentro de la misma rama ya revisada en G1/G2.

## Tareas

| Task | Título | Depende de | Estimación | CAs |
| :--- | :--- | :--- | :--- | :--- |
| 001 | Escribir la guía de flujo de componentes | ninguna | M | CA-1, CA-3, CA-4, CA-6 (parcial), CA-10, CA-11 |
| 002 | Escribir la guía de mantenimiento del harness | ninguna | M | CA-2, CA-5, CA-6 (parcial), CA-10, CA-11 |
| 003 | Enlazar las guías y verificar los criterios | 001, 002 | S | CA-6 (completo), CA-7, CA-8, CA-9 |

--- 

Aprobado por: Juan Moreno — 2026-12-06 (gate G2: design.md + tasks/)
