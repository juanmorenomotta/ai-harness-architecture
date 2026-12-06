# verify.md — guias-flujo-trabajo

- **Feature**: `guias-flujo-trabajo`
- **Verificador**: sesión del asistente (ver nota de independencia en §6)
- **Fecha**: 2026-12-06
- **Rama**: `spec/guias-flujo-trabajo`
- **Veredicto**: **PASS-CON-NOTAS**

---

## 1. Trazabilidad — criterios del scope contra evidencia

| CA | Criterio | Evidencia | Resultado |
| :--- | :--- | :--- | :--- |
| CA-1 | `docs/flujo-componentes.md` con las secciones del alcance | 9 secciones `##` (8 numeradas + Referencias) | ✅ |
| CA-2 | `docs/flujo-mantenimiento-harness.md` con las 5 secciones | 7 secciones `##` (6 numeradas + Referencias) | ✅ |
| CA-3 | Cada fase: agente + prompt literal + artefacto | `flujo-componentes.md:45-103` — fases 1–4 con los 3 elementos cada una | ✅ |
| CA-4 | Cross con `qr-publico`, backend/frontend separados, contrato | `flujo-componentes.md:51-52` y sección 4 completa | ✅ |
| CA-5 | Prohibición maintainer desde feature fallida | `flujo-mantenimiento-harness.md:132-134` | ✅ |
| CA-6 | ≥ 6 referencias ADR por guía | Guía 1: **8 distintos** (012, 013, 016, 019, 020, 021, 022, 023). Guía 2: **6 distintos** (004, 007, 016, 017, 019, 022) | ✅ |
| CA-7 | Enlaces desde README e inicio | `README.md:221-224` (sección «Guías operativas»), `docs/inicio-harness-sdd.md:9-11` | ✅ |
| CA-8 | `validate_harness.py` COHERENTE | Ejecución real: **136 comprobaciones, COHERENTE, exit 0**. Advertencia única: `$schema` colgante (pendiente 16, conocido y registrado) | ✅ |
| CA-9 | Rama + un commit por task + push | `git log origin/main..HEAD`: `b239226` (task 001), `938c3b8` (task 002), `6b96647` (task 003); sync `0 0` con origin | ✅ |
| CA-10 | Sección «¿En qué estoy trabajando?» abre ambas guías | `flujo-componentes.md:10`, `flujo-mantenimiento-harness.md:11` | ✅ |
| CA-11 | Todo prompt de ejemplo declara ámbito | Inspección: todos los bloques de prompt llevan «componente backend» o «del harness» | ✅ |

**Gates**: G1 registrada en `scope.md:121`; G2 registrada en `design.md:103`.

## 2. Ejecución del gate

```
== Validación del harness ==
  Comprobaciones: 136
  Parser YAML: PyYAML
  ! harness.config.json: '$schema' apunta a './.harness/harness.config.schema.json', que no existe (referencia colgante)
== COHERENTE ==
Advertencias: 1 (no bloquean)
```

Feature documental: `init.sh` no tiene código que evaluar (lint/tests en SKIP por diseño). El
gate aplicable es el validador de coherencia, ejecutado y en verde.

## 3. Alcance (un commit por tarea, sin tocar fuera de la lista)

| Commit | Task | `git show --stat` |
| :--- | :--- | :--- |
| `b239226` | 001 | solo `docs/flujo-componentes.md` (+225) |
| `938c3b8` | 002 | solo `docs/flujo-mantenimiento-harness.md` (+178) |
| `6b96647` | 003 | solo `README.md` y `docs/inicio-harness-sdd.md` (+24/−3) |

Ningún commit toca `AGENTS.md`, `.harness/`, `.agents/`, `init.sh` ni CI (R4 ✅).

## 4. Regresión

No se eliminaron ni debilitaron tests (R7 N/A: feature documental, `tests/` intacto).
Documentos previos no modificados salvo los declarados en la task 003.

## 5. Reglas de oro

| R | Estado | Nota |
| :--- | :--- | :--- |
| R1 (spec antes de código) | CUMPLIDA | scope → G1 → design/tasks → G2 → implementación |
| R2 (1 task = 1 commit) | CUMPLIDA | ver §3 |
| R3 (nunca auto-merge) | CUMPLIDA | PR pendiente de merge humano (G3) |
| R4 (no tocar el harness) | CUMPLIDA | diff limpio; el cambio de `permissions.yaml` fue PR separado previo |
| R5 (criterios verificables) | CUMPLIDA | los 11 CA tienen comando u observación binaria |
| R6 (gate único) | CUMPLIDA | validador ejecutado, sin saltarse checks |
| R7 (no debilitar tests) | N/A | feature documental |
| R8 (alcance no crece) | CUMPLIDA | D8 entró por decisión del responsable y quedó registrada en scope |
| R9 (sin secretos) | CUMPLIDA | sin credenciales en los documentos |
| R10 (artefactos en disco) | CUMPLIDA | todo el flujo quedó en `.spec/guias-flujo-trabajo/` |

## 6. Deuda registrada (notas del PASS-CON-NOTAS)

1. **Sin arranque en frío (ADR-016)**: las tasks 001–003 y esta verificación se ejecutaron
   en la conversación del orquestador, con contexto previo, no en conversaciones nuevas por
   agente. El resultado se verificó contra disco, pero el protocolo no se ejercitó.
   *Pago*: próxima feature (componentes) con conversación nueva por fase.
2. **Verificador no independiente**: la misma sesión desarrolló y verificó (models.yaml
   asigna al verifier un modelo distinto precisamente para evitar error correlacionado).
   La verificación se hizo contra comandos y evidencia, no contra lo declarado por el
   developer; aun así, la independencia formal falta.
   *Pago*: ejercitar `sdd-verifier` con su modelo asignado en la próxima feature.
3. **Línea de G1 escrita por el agente** (previo a D8): la aprobación de G1 en
   `scope.md:121` la redactó el asistente tras la aprobación en chat. D8 (posterior) lo
   prohíbe; G2 ya la escribió el humano. *Pago*: ya aplicado desde D8; no requiere acción.
4. **`$schema` colgante** en `harness.config.json`: pendiente 16 conocido, no bloqueante.

## 7. Veredicto

**PASS-CON-NOTAS** — los 11 criterios tienen evidencia verificable; la deuda (1–4) está
registrada con su forma de pago. La feature queda lista para **G3: revisión y merge del PR
por el humano** (nunca auto-merge, R3).
