# Tarea 002 — Escribir la guía de mantenimiento del harness

- **Feature**: `guias-flujo-trabajo`
- **Criterios de scope**: CA-2, CA-5, CA-6 (parcial), CA-10, CA-11
- **Depende de**: ninguna
- **Estimación**: M
- **Rama**: `spec/guias-flujo-trabajo` (convención declarada en design.md)

## Objetivo

Crear `docs/flujo-mantenimiento-harness.md`: la guía operativa para mantener el harness
con el rol `harness-maintainer`, incluidas sus restricciones.

## Archivos

- `docs/flujo-mantenimiento-harness.md` (crear)

## Criterio de aceptación

- [ ] **CA-2**: el documento contiene las 5 secciones del design (ámbito, qué mantiene el
      maintainer, flujo paso a paso, regla crítica, propagación a componentes).
      Verificación: `grep -c "^## " docs/flujo-mantenimiento-harness.md` ≥ 5
- [ ] **CA-5**: la guía declara explícitamente que está prohibido invocar al maintainer
      desde el contexto de una feature fallida.
      Verificación: `grep -ni "feature fallida" docs/flujo-mantenimiento-harness.md`
- [ ] **CA-10**: la sección de apertura es «¿En qué estoy trabajando?» con la tabla
      harness vs componente.
      Verificación: `grep -n "¿En qué estoy trabajando?" docs/flujo-mantenimiento-harness.md`
- [ ] **CA-11**: ningún prompt de ejemplo carece de ámbito declarado («del harness»).
      Verificación: inspección de los bloques de prompt
- [ ] **CA-6 (parcial)**: al menos 6 referencias `ADR-` en la guía.
      Verificación: `grep -o "ADR-0[0-9][0-9]" docs/flujo-mantenimiento-harness.md | sort -u | wc -l` ≥ 6

## Evidencia para el Verifier

Archivo `docs/flujo-mantenimiento-harness.md` en disco con las 5 secciones; salida de los
greps anteriores pegada en verify.md por el Verifier.

## Notas de implementación

- La guía debe incluir la regla de gates (D8): toda aprobación humana del mantenimiento
  (revisión del diff, merge del PR) la ejecuta y registra el humano, nunca un agente.
- La lista de rutas escribibles/protegidas del maintainer se toma literal de
  `.agents/policies/permissions.yaml` (anclaje harness, ADR-022) y ADR-007/ADR-017: puede
  **ampliar** el gate, nunca vaciarlo (el validador lo comprueba).
- El flujo incluye el paso post-merge: `bash scripts/sync-adapters.sh` (si cambiaron
  roles o modelos) + `python scripts/validate_harness.py` debe seguir COHERENTE.
- La propagación a componentes explica el bump de `.harness/harness.version` (ADR-004) y
  enlaza a la Guía 1 §5 (re-instanciación) — sin duplicar el procedimiento.
- Mismo formato que la Guía 1: prompts literales con ámbito «del harness», tablas,
  referencias ADR por regla.

## Fuera de alcance de esta tarea

- La guía de componentes (task 001).
- Enlaces desde README/inicio (task 003).
- Cambiar permisos, roles o scripts del harness.
