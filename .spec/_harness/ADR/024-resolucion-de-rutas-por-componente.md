# ADR-024 — Resolución de rutas por componente: registro central y salida generada

- **Fecha**: 2026-12-10
- **Estado**: `propuesta` (pasa a `aceptada` al aprobarse G2)
- **Decisor**: `sdd-tech-lead` + aprobación humana (gate G2)
- **Feature**: `perfiles-por-componente`
- **Tareas afectadas**: 001, 002, 003, 004, 005, 006, 007
- **Reemplaza a**: ADR-023 (solo en su enlace de activación; el modelo de perfiles sigue vigente)

## Contexto

ADR-023 decidió que las reglas de codificación por tecnología viven en `profiles/<stack>/` y se
**referencian** desde el workspace, no se copian. La decisión era correcta en su principio y quedó
incompleta en su mecanismo.

Verificado el 2026-12-06 y confirmado en el `scope.md` de esta feature:

1. El editor descubre **solo** archivos con sufijo `*.instructions.md`. Los perfiles se llamaban
   `instructions.md`, así que no se listaban (corregido a `<stack>.instructions.md`).
2. `applyTo` es un **glob literal** evaluado contra la raíz del workspace, sin variables ni
   herencia de carpeta. Un `applyTo: "<componente>/**/*.php"` **no casa con ningún archivo**.
3. El nombre de la carpeta de un componente **no puede vivir en el perfil**: es un dato de la
   instalación. El responsable fijó que un mismo stack puede tener varios componentes en rutas
   distintas (`backend/`, `services/parking/`).

Conclusión: entre la plantilla y la regla activa falta un paso de resolución, y ese paso no puede
ser una decisión del perfil porque el perfil desconoce el workspace.

## Decisión

**El inventario de componentes se declara en un registro central versionado
(`.harness/components.yaml`) y un generador determinista produce, dentro del harness, un archivo
`*.instructions.md` por componente y plantilla, con el token `<componente>` ya resuelto a la ruta
real. La salida se versiona y el validador falla si deriva.**

Concretamente:

- **Salida**: `ai-harness-architecture/.github/instructions/<componente>[-<plantilla>].instructions.md`.
- **Generador**: `scripts/generate_component_instructions.py`, con `--check` **por defecto** y
  escritura solo bajo `--write`. La carpeta de salida es fija, sin parámetro.
- **Verificación**: `validate_harness.py` recalcula el plan en memoria y compara byte a byte; falta,
  sobra o difiere → `exit 1`.
- **Consumo**: `chat.instructionsFilesLocations` apunta a la carpeta generada y **deja de listar**
  los directorios de perfil, para no ofrecer entradas que nunca aplicarían.
- **Ejecutor**: `harness-maintainer`, por ser maquinaria del molde (ADR-007) y por la regla de
  frontera de `docs/flujo-mantenimiento-harness.md` §2.

## Alternativas consideradas

| Alternativa | Pros | Contras | Por qué se descarta |
| :--- | :--- | :--- | :--- |
| **A. Configuración por perfil** (`profiles/<stack>/components.yaml`) | Local al stack; un archivo por tecnología | La ruta no es propiedad del stack; «¿qué componentes hay?» exige recorrer N carpetas; cambiar el stack de un componente mueve su entrada | Crea un segundo origen de rutas frente a `.agents/policies/permissions.yaml`, que ya las centraliza. Es el patrón de divergencia que el repo documenta 7 veces |
| **B. Globs por tecnología** (`**/*.php`) sin generación | Cero herramienta | Casa `vendor/` y `node_modules/`; dos frameworks PHP se contaminan; imposible distinguir dos componentes del mismo stack | No satisface AC-2 ni AC-3 por construcción |
| **C. Copiar el perfil a cada componente** | Detección nativa | N copias que divergen en silencio | Viola ADR-022 y ADR-023: es lo que el harness eliminó dos veces |
| **D. Registrar los componentes en `harness.config.json`** | Ya es configuración del harness | Mezcla identidad del molde con inventario de la instalación; el archivo es `protected_paths` de todos los roles | Acopla datos de la instalación a un archivo protegido por el molde |
| **E. La elegida** | Un origen; determinista; verificable; mismo patrón que `sync-adapters.sh` | Un script y un check más que mantener | — |

## Consecuencias

**Positivas**

- Un perfil de tecnología deja de nombrar componentes: la restricción dura del scope queda
  garantizada por diseño, no por disciplina.
- Añadir un componente del mismo stack son **dos acciones** (entrada en el registro + `--write`).
- La deriva es visible: editar a mano un generado rompe el validador.
- Se cierra el pendiente 17 con una causa raíz documentada, no con un parche de `applyTo`.

**Negativas / deuda asumida**

- **La barrera de escritura es declarativa, no efectiva.** Los roles con tool `execute` no están
  limitados por `writable_paths`: un script que escriba por defecto sería una vía para tocar rutas
  protegidas. Mitigación: `--check` por defecto, `--write` explícito y carpeta de salida fija.
  Mientras el harness no pueda acotar `execute`, esto sigue siendo una convención verificable solo
  a posteriori (el `git diff` del PR).
- Los generados **son** duplicación de las plantillas, por definición. Se acepta a cambio de que la
  duplicación sea mecánica y esté chequeada; la alternativa es que cada componente reescriba reglas.
- La activación depende de un ajuste **manual** del workspace (copiar `settings.json`), como el
  resto de `templates/workspace`.
- El registro puede contener entradas muertas; se convierten en fallo porque la validación exige que
  la carpeta exista.

**Neutrales**

- `profiles/**` no cambia de forma: sigue siendo la plantilla con token.
- Los componentes no reciben nada nuevo.
- Los ADR siguen en un único lugar (`.spec/_harness/ADR/`), por decisión del responsable.

## Correcciones registradas (sin reescribir el histórico)

- **ADR-023**: su enlace de activación queda reemplazado por este ADR. El modelo de perfiles
  (datos opt-in, referenciados, no copiados) sigue vigente y correcto.
- **ADR-021**: describe los componentes como «repositorio instanciado». Aclarado por el responsable
  (2026-12-10): «repositorio instanciado» y «carpeta del clonado de un repositorio dentro del
  workspace» son **la misma cosa**, así que ADR-021 **no queda desactualizado** ni necesita
  corrección. Este ADR opera con esa definición.
- **`.spec/perfiles-tecnologia/verify.md`** (deuda 2) daba la activación por resuelta al re-copiar
  `settings.json`. Era falso por los dos motivos de §Contexto; no se reescribe esa evidencia.

## Cómo revertir esta decisión

Volver a apuntar `chat.instructionsFilesLocations` a los directorios de perfil y eliminar el
generador y su check. Coste bajo en código; el precio es volver al estado actual: perfiles
descubiertos y nunca aplicados, y ninguna forma de que dos componentes del mismo stack tengan reglas
distintas. Si se revierte, el pendiente 17 vuelve a estar abierto.

## Referencias

- `scope.md` de `perfiles-por-componente` (AC-1..AC-10, S1..S5, C1..C5)
- `design.md` de `perfiles-por-componente` (§2 flujo, §3 interfaces, §6 riesgos)
- ADR-023 (perfiles referenciados), ADR-022 (agentes solo en el harness), ADR-007 (rol maintainer)
- `docs/flujo-mantenimiento-harness.md` §2 (frontera de roles)
- Documentación de VS Code sobre ubicaciones y activación de instrucciones (verificada 2026-12-06)
