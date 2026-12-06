# Tarea 001 — Escribir la guía de flujo de componentes

- **Feature**: `guias-flujo-trabajo`
- **Criterios de scope**: CA-1, CA-3, CA-4, CA-6 (parcial), CA-10, CA-11
- **Depende de**: ninguna
- **Estimación**: M
- **Rama**: `spec/guias-flujo-trabajo` (convención declarada en design.md)

## Objetivo

Crear `docs/flujo-componentes.md`: la guía operativa para desarrollar y mantener
componentes con los agentes del harness.

## Archivos

- `docs/flujo-componentes.md` (crear)

## Criterio de aceptación

- [ ] **CA-1**: el documento contiene las 8 secciones del design (ámbito, feature, bugfix,
      cross, re-instanciación, componente nuevo, fallos, errores de ámbito).
      Verificación: `grep -c "^## " docs/flujo-componentes.md` ≥ 8
- [ ] **CA-3**: cada fase del flujo de feature (init, tech-lead, developer, verifier)
      incluye agente, prompt literal con ámbito y artefacto producido.
      Verificación: inspección de la sección 2; cada fase tiene bloque de prompt
- [ ] **CA-4**: el caso cross usa `qr-publico` con backend y frontend separados y menciona
      el contrato. Verificación: `grep -n "qr-publico" docs/flujo-componentes.md` y
      `grep -n "contrato" docs/flujo-componentes.md` producen resultados
- [ ] **CA-10**: la sección de apertura es «¿En qué estoy trabajando?» con la tabla
      harness vs componente. Verificación: `grep -n "¿En qué estoy trabajando?" docs/flujo-componentes.md`
- [ ] **CA-11**: ningún prompt de ejemplo carece de ámbito declarado.
      Verificación: inspección — todo bloque de prompt contiene «componente» o «del harness»
- [ ] **CA-6 (parcial)**: al menos 6 referencias `ADR-` en la guía.
      Verificación: `grep -o "ADR-0[0-9][0-9]" docs/flujo-componentes.md | sort -u | wc -l` ≥ 6

## Evidencia para el Verifier

Archivo `docs/flujo-componentes.md` en disco con las 8 secciones; salida de los greps
anteriores pegada en verify.md por el Verifier.

## Notas de implementación

- La guía debe mostrar **quién escribe la aprobación de cada gate** (D8): el humano, con
  su propia mano, en el artefacto (`Aprobado por: <nombre> — <fecha> (gate GN)` en
  `scope.md` para G1 y en `design.md` para G2; G3 es el merge del PR en la plataforma).
  Nunca la escribe un agente por él.
- La tabla de ámbito (sección 1) se deriva de `permissions.yaml` (rutas prefijadas por
  componente) y de ADR-022 (agentes solo en el harness): no inventar señales nuevas.
- El ejemplo cross (sección 4) sigue el flujo acordado con el responsable: una
  especificación de negocio, fan-out humano con dos lanzamientos de `sdd-init` (dos
  conversaciones nuevas, mismo slug `qr-publico`), backend = validación del QR + estado +
  respuesta; frontend = mostrar la respuesta según contrato (ADR-013).
- Prompts literales en bloques de código, en español, con el ámbito declarado.
- Formato del repo: encabezados `#`/`##`, tablas para decisiones, Mermaid solo si aporta.

## Fuera de alcance de esta tarea

- La guía de mantenimiento del harness (task 002).
- Enlaces desde README/inicio (task 003).
- Crear o modificar roles, skills, scripts, `AGENTS.md`, `.harness/`, `.agents/`.
