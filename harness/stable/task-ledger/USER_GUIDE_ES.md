# task-ledger — Guía rápida

[Inicio](./README.md) · [Guía en inglés](./USER-GUIDE.md) · [Arquitectura](./docs/architecture.md) · [Flujos y controles](./docs/flow.md)

## Skills

- **`tl-task`:** init, capturar, buscar, formalizar, organizar, comprobar el registro, cerrar, reabrir, listar, exportar.
- **`tl-impact`:** análisis de impacto de una ficha en el chat, de solo lectura.

## Instalación

Desde este repo, con el installer (solo proyecto):

```bash
./install.sh harness --project ~/app --items task-ledger
```

Copia `tl-task` y `tl-impact` en `.claude/skills/` (Claude Code) y/o `.agents/skills/` del proyecto. No copia el
paquete ni toca `.local/task-ledger/`.

Alternativa manual: copiar las dos carpetas juntas.

```bash
mkdir -p ~/app/.claude/skills
cp -R harness/stable/task-ledger/skills/tl-task harness/stable/task-ledger/skills/tl-impact ~/app/.claude/skills/
```

Opcional: copiá la plantilla `agents/<agente>/tl-impact-reader.*` en `.claude/agents/`, `.opencode/agents/`
o `.codex/agents/` para que `tl-impact` corra en su propio contexto. Usa el modelo de la sesión; para
otro, cambialo en tu copia o en el default de subagentes del agente
([detalle](./USER-GUIDE.md#impact-subagent)).

## Primer uso

> "tl-task init"

Muestra el destino (por defecto `<repo>/.local/task-ledger/`, o `<workspace>/.local/task-ledger/` si el repo
está en una carpeta `repo/`) y espera confirmación. Crea solo `config.yaml` y
`tasks/` y no sobrescribe la config. Si queda dentro del checkout, advierte que `.local/` no queda ignorado por
Git; no edita `.gitignore`.

## Flujos

- **Capturar:** "nueva ficha: el login falla en Safari". Busca antes fichas parecidas y guarda un `draft` con
  `id`, `status`, `updated_at`, título y descripción. Sin `type` si nadie lo clasificó; lo que falta va en
  `## Open questions`.
- **Formalizar:** "formalizá TL-001 para corregirlo". Lee código y docs antes de preguntar, propone `type` y
  plantea las decisiones que cambian comportamiento o aceptación. Con todo resuelto, pasa a `ready`.
- **Retomar:** "retomá TL-001". Alcanza con la ficha.
- **Duplicado:** explica en qué coincide y en qué difiere y pregunta. Si confirmás, suma lo nuevo a la
  principal con su procedencia; la secundaria lleva `duplicate_of` y conserva su estado.
- **Sugerencia de impacto:** cuando una ficha queda en `ready` y toca algo que se usa en otros lugares,
  varios flujos o una migración, `tl-task` sugiere `tl-impact` en una línea con el motivo. Nunca lo corre solo.
- **Refs:** guardan solo lo que el código no muestra: diseños, trackers, backlog, `impact.md`, docs o
  ADRs. Los archivos de código se nombran en el cuerpo, donde se entiende para qué importan. Cada ref
  nueva ocupa una línea con una etiqueta corta.
- **Impacto:** "tl-impact TL-001" devuelve Evidence / Hypotheses / Not verified sin escribir nada. Para
  guardarlo, pedí «Guardá ese análisis en TL-001». El primer guardado es directo. Podés pedir
  análisis y guardado juntos. Volver a analizar conserva el informe previo. Para reemplazarlo,
  confirmá el cambio o pedí el reemplazo explícitamente. Si aceptás un ajuste propuesto a la ficha,
  `tl-task` lo aplica en la misma conversación. El código del proyecto queda intacto.
- **Exportar:** «Exportá TL-001». Devuelve un Markdown con título, objetivo principal y descripción,
  que empieza con un resumen. Al llegar a `ready`, la skill ofrece la exportación una vez.
  Si pedís guardarla, queda en `drafts/`. El enlace del tracker va a `refs` con `kind: tracker`.
  El estado local se conserva.
- **Cerrar:** solo cuando lo pedís, sin exigir PR. Agrupa en una pregunta las comprobaciones materiales pendientes que aún no aceptaste. Los pasos sin marcar se informan sin exigir otra confirmación.

## Organizar y consultar

- «Registrá y formalizá un Spike para comparar proveedores de login móvil. Entregá una tabla de flujos con fuentes». Una investigación explícita usa `research`. Investigar un fallo puede seguir siendo un `bug`.
- «Registrá una idea» crea un borrador sin tipo. Podés consultar, buscar, exportar y cerrar las fichas `idea` existentes. Para volver a formalizarlas, confirmá un tipo nuevo. Si las reabrís sin reclasificar, quedan en `draft`.
- «Proponé cómo dividir TL-002». Usá Scope para los límites, Checklist para pasos internos e hijas para entregables propios. Al promover un paso se verifica la hija antes de retirar el checkbox.
- «Mové TL-003 debajo de TL-002». Solo cambia el padre de TL-003. La rama conserva sus IDs, rutas y estados. «TL-003 depende de TL-004» registra un vínculo que se conserva al cerrar TL-004.
- «Agregá #Auth y mobile a TL-003». Se guardan en minúsculas. «Listá bugs o features con auth y mobile» exige ambos tags e incluye cerradas.
- «Mostrame las decisiones de TL-003» o «Mostrame el árbol de TL-002 y el resumen por estado». Consultar no inicia la formalización ni cambia archivos.
- «Revisá la integridad del registro de task-ledger con check». Informa cobertura, errores, IDs repetidos, vínculos rotos, ciclos y fichas legacy sin reparar nada.
- «Cerrá solo el padre» o «Cerrá toda la rama». Si quedan comprobaciones materiales pendientes, indicá si aceptás cerrar con ellas pendientes. Podés informar si se completó, canceló, duplicó o reemplazó el trabajo. Al reabrir, el cierre pasa al historial y se revalida el estado.

## Formato de exportación

En `init` podés guardar `export_format: generic` o `export_format: jira`. Si omitís la preferencia,
se usa el formato genérico. «Exportá TL-001 para Jira» aplica el formato solo a esa salida.
«Usá Jira como formato de exportación por defecto» guarda la preferencia del proyecto.

Se exporta una ficha por vez con los límites pertinentes y el contexto confirmado indispensable
del padre. Pedí expresamente la checklist o un resumen de las hijas si los necesitás.

En Jira, pegá el título en Título y el objetivo más la descripción en Descripción.

## Backlog opcional

> “Armá `backlog-invoices.md` con estos pedidos. Conservá sus condiciones, revisá qué cubren las fichas existentes y mostrame la propuesta antes de guardar”.

Revisá la descripción propuesta y el siguiente paso de cada pedido antes de guardar. Podés usar
`backlog.md` para la lista general o nombrar otra. Las listas se guardan en `backlog/`, junto a `tasks/`.
Si indicás una ruta explícita, podés guardar la lista antes de inicializar el registro.

`Pending` reúne los pedidos que requieren una acción. Cuando promociones un pedido o confirmes que ya
tiene un TL, pasa a `Registered` con su texto validado y el enlace. Una ficha `draft` alcanza. Los pedidos
cubiertos o que decidas rechazar quedan en `Resolved` con el resultado.

Si hay pedidos independientes, acordá la división y dejá el resto pendiente. Para un objetivo
compuesto podés pedir «Registrá este pedido y proponé cómo dividirlo». La entrada enlaza solo al padre.

## Estados

`draft` (incompleta o esperando decisión) · `ready` (lista para trabajar, no validada) · `closed` (inactiva, no
implica que todo pasó). Consultá las [reglas de `ready` por tipo](./skills/tl-task/references/task-contract.md#ready-rules).

## Qué no hace

No sincroniza ni escribe en trackers, no corre pruebas ni reviews, no abre PRs, no invoca otros harnesses, no
usa `priority`, y usa Git solo local, de lectura y cuando aporta.
