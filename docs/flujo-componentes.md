# Flujo de trabajo con componentes — guía operativa

> **Para quién**: el humano orquestador que desarrolla o mantiene componentes (backend,
> frontend, o futuros) usando los agentes del harness.
> **Regla de oro**: los agentes viven solo en el harness (ADR-022); el humano orquesta
> desde la raíz del workspace; una fase = una conversación nueva (ADR-016).

---

## 1. ¿En qué estoy trabajando?

Antes de lanzar cualquier agente, responde estas cuatro señales. Si alguna no coincide
con tu intención, **detente**: estás a punto de escribir en el repo equivocado.

| Señal | Trabajo EN el harness | Trabajo EN un componente |
| :--- | :--- | :--- |
| **Prompt declara** | `…, del harness: …` | `…, componente backend: …` (o `frontend`) |
| **Rama que creas** | `spec/<slug>` en `ai-harness-architecture` | `spec/<slug>` en `backend/` o `frontend/` |
| **`.spec/` de destino** | `ai-harness-architecture/.spec/<slug>/` | `backend/.spec/<slug>/` |
| **Permisos aplicables** | rutas `ai-harness-architecture/**` en `permissions.yaml` | rutas `backend/**` / `frontend/**` |

Las dos primeras las controlas tú; las dos últimas las impone la política
(`.agents/policies/permissions.yaml`, ADR-022). Si el agente no puede escribir donde
esperabas, la política es la fuente de verdad — no la improvisación.

---

## 2. Flujo de feature nueva (ciclo SDD completo)

Cuatro fases, tres gates humanos. Cada fase se lanza en **conversación nueva** con el
agente correspondiente seleccionado en el chat de VS Code, desde la raíz del workspace.

```mermaid
flowchart LR
    H[Humano orquestador] -->|prompt con ámbito| I[sdd-init]
    I --> S[scope.md] --> G1{G1: humano}
    G1 -->|aprobado| T[sdd-tech-lead]
    T --> D[design.md + tasks/] --> G2{G2: humano}
    G2 -->|aprobado| Dev[sdd-developer × N tasks]
    Dev --> C[código + 1 commit por task] --> V[sdd-verifier]
    V --> VM[verify.md] --> G3{G3: humano}
    G3 -->|aprobado| M[merge del PR]
```

### Fase 1 — sdd-init

- **Agente**: `sdd-init`
- **Prompt literal** (ejemplo con ámbito declarado):

  ```
  Feature qr-publico, componente backend: el requerimiento es validar accesos QR
  públicos. Lee AGENTS.md y escribe .spec/qr-publico/scope.md según tu rol.
  ```
- **Artefacto**: `backend/.spec/qr-publico/scope.md`
- **Gate G1**: el humano lee el scope y escribe **con su propia mano** en el archivo:

  ```
  Aprobado por: <tu nombre> — <fecha> (gate G1)
  ```
  Ningún agente escribe esta línea por ti (regla D8 de `.spec/guias-flujo-trabajo`):
  una aprobación redactada por un agente es una evidencia fabricable (AGENTS.md §7).

### Fase 2 — sdd-tech-lead

- **Agente**: `sdd-tech-lead`, conversación nueva
- **Prompt literal**:

  ```
  Feature qr-publico, componente backend: lee .spec/qr-publico/scope.md (aprobado
  en G1) y produce design.md + tasks/ según tu rol.
  ```
- **Artefactos**: `backend/.spec/qr-publico/design.md` y `backend/.spec/qr-publico/tasks/NNN-*.md`
- **Gate G2**: el humano revisa diseño y tareas, y escribe en `design.md`:

  ```
  Aprobado por: <tu nombre> — <fecha> (gate G2: design.md + tasks/)
  ```

### Fase 3 — sdd-developer

- **Agente**: `sdd-developer`, **una conversación nueva por tarea** (R2: una tarea = un commit)
- **Prompt literal**:

  ```
  Feature qr-publico, componente backend: implementa la task 001.
  Lee AGENTS.md, luego .spec/qr-publico/design.md y .spec/qr-publico/tasks/001-*.md.
  Ejecuta bash init.sh como gate. Haz commit "sdd: task 001 - <descripción>".
  ```
- **Artefacto**: código + **un** commit `sdd: task NNN - …` por tarea.
- Si el developer devuelve `BLOQUEO: …`, no improvises: lee la evidencia y decide tú.

### Fase 4 — sdd-verifier (+ opcional sdd-security-reviewer)

- **Agente**: `sdd-verifier`, conversación nueva. Si la feature toca auth, entrada
  externa o credenciales, añade `sdd-security-reviewer` en otra conversación.
- **Prompt literal**:

  ```
  Feature qr-publico, componente backend: verifica las tasks contra
  .spec/qr-publico/tasks/ y el código. Escribe .spec/qr-publico/verify.md con
  PASS, PASS-CON-NOTAS o FAIL, según tu rol.
  ```
- **Artefacto**: `backend/.spec/qr-publico/verify.md`
- **Gate G3**: el humano revisa `verify.md`, abre/revisa el PR y **mergea en la
  plataforma**. Ningún agente mergea (R3).

---

## 3. Flujo de bugfix (fuera del ciclo SDD)

Aplica cuando el cambio es una corrección acotada de comportamiento ya especificado.

1. Rama `fix/<descripcion-corta>` en el componente.
2. `sdd-developer` en conversación nueva:

   ```
   Componente backend, fix: el endpoint /api/qr rechaza QR válidos con espacios.
   Corrige el trim en la validación, agrega el test que lo cubre, ejecuta
   bash init.sh y haz commit "fix: aceptar QR con espacios".
   ```
3. PR → revisión y merge humanos.

**Cuándo NO es fix**: si la corrección cambia el comportamiento acordado, amplía el
alcance o contradice la spec, ya no es bugfix — requiere spec (R8). Registra el caso en
`verify.md` o un ADR y escala.

---

## 4. Caso cross-componente: una especificación, dos componentes

Una sola especificación de negocio puede producir una feature **por componente**. El
reparto lo hace el humano (fan-out humano, ADR-021); no existe agente orquestador que lo
haga solo.

**Ejemplo: `qr-publico`.** El requerimiento: el visitante escanea un QR y el sistema
valida el acceso.

| Componente | Su parte de la especificación |
| :--- | :--- |
| `backend` | Validar que el QR leído está actualizado y existe; validar el estado; actualizarlo; devolver la respuesta |
| `frontend` | Mostrar la respuesta del backend según el **contrato** versionado (ADR-013) |

**Ejecución**:

1. Conversación nueva → `sdd-init` con prompt `…, componente backend: …` →
   `backend/.spec/qr-publico/scope.md` (la vista backend).
2. **Otra** conversación nueva → `sdd-init` con prompt `…, componente frontend: …` →
   `frontend/.spec/qr-publico/scope.md` (la vista frontend: qué respuesta muestra).
3. Cada componente sigue su propio ciclo (§2) con sus gates.
4. La frontera entre ambos es el **contrato** del backend (`api/openapi.yaml`,
   versionado); el frontend lo referencia con pin, sin copiarlo (ADR-012/ADR-013).
   Verificar esa compatibilidad es el gate G4 (pendiente de implementación, ADR-013).

Una especificación también puede afectar **un solo** componente: se declara así en el
prompt y solo se lanza `sdd-init` ahí.

---

## 5. Caso re-instanciación: actualizar un componente a un harness nuevo

**Señal**: al ejecutar `Harness: verificar instancia <componente>` (o
`instantiate_harness.py --check`), el aviso *«instancia en harness X; este árbol va por
Y»* indica que el harness subió de versión.

**Qué se regenera** al re-instanciar: la ley (`AGENTS.md`, generada — nunca editada a
mano), `init.sh`, `harness.config.json`, la procedencia (`.harness/instanced.json`).

**Qué NO se toca**: el `.spec/` propio del componente, su código y su historia git
(ADR-019).

**Pasos**:

1. Commitea o descarta cualquier trabajo pendiente del componente.
2. Re-instancia desde el harness (task `Harness: instanciar …` o el comando equivalente).
3. Revisa el diff del componente (debería limitarse a ley, gate y config).
4. Commit `chore: re-instanciar harness <versión>` y PR con merge humano.

---

## 6. Caso componente nuevo en el workspace

1. **Instanciar**: task `Harness: instanciar componente (genérico)` del workspace
   (o `python ai-harness-architecture/scripts/instantiate_harness.py --name <nombre>
   --target <ruta>`).
2. **PR humana de permisos**: agregar las rutas del componente a
   `.agents/policies/permissions.yaml` del harness, usando el fragmento del perfil de
   stack correspondiente (`profiles/<stack>/permissions.yaml`, ADR-023). Si el stack no
   tiene perfil, créalo primero (ver README §Perfiles de tecnología).
3. **Primera feature**: `sdd-init` en conversación nueva, con el ámbito del componente
   nuevo en el prompt.

---

## 7. Manejo de fallos

| Situación | Qué hacer | Qué NO hacer |
| :--- | :--- | :--- |
| **Gate FAIL** (`init.sh` rojo) | El developer corrige la causa en el código y reintenta | Tocar `init.sh`, desactivar checks o debilitar tests (R6, R7) |
| **Agente devuelve `BLOQUEO:`** | Leer razón y evidencia; el humano decide (aprobar, replantear, escalar) | Presionar al agente para que "lo intente igual" (§6 de AGENTS.md) |
| **`verify.md` = FAIL** | La tarea vuelve al `sdd-developer` en conversación nueva con la causa raíz | Editar `verify.md` para que diga PASS |
| **Conflicto scope vs design** | Bloquear y resolver con el humano antes de implementar | Interpretar ambigüedades por cuenta del agente (R5) |

---

## 8. Errores comunes de ámbito (y su corrección)

| Error | Consecuencia | Corrección |
| :--- | :--- | :--- |
| Lanzar un agente **sin declarar el componente** en el prompt | El agente no sabe dónde escribir: bloqueo o artefacto en el repo equivocado | Todo prompt lleva `componente <nombre>` o `del harness` |
| Abrir VS Code **en la carpeta del componente** en vez de la raíz del workspace | Los agentes del harness no aparecen en el selector | Abrir siempre la raíz del workspace; el `.vscode/` vive ahí (ADR-022) |
| Lanzar la siguiente fase **en la misma conversación** | El agente hereda contexto y deja de leer disco: se salta artefactos | Una fase = una conversación nueva (ADR-016) |
| Pedirle al agente que **escriba tu línea de aprobación** | El gate se vuelve fabricable: evidencia sin valor | El humano escribe `Aprobado por:` con su propia mano (D8) |
| Escribir artefactos de un componente **dentro del harness** | Se contamina el molde con trabajo de una instancia | Los artefactos de un componente van en SU repo (ADR-012) |

---

## Referencias

- `AGENTS.md` — ley (R1–R10, §5 DoD, §6 arranque en frío, §7 gates)
- Skill `sdd-orchestrator` — tabla de fases y reglas de delegación
- ADR-012 (un nivel: el repositorio) · ADR-013 (contrato versionado, G4) ·
  ADR-016 (conversación nueva) · ADR-019 (instanciador y `--check`) ·
  ADR-020 (un clon por aplicación) · ADR-021 (fan-out humano) ·
  ADR-022 (agentes solo en el harness) · ADR-023 (perfiles de tecnología)
- [`flujo-mantenimiento-harness.md`](./flujo-mantenimiento-harness.md) — la otra guía
