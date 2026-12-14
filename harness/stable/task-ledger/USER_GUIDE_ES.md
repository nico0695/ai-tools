# task-ledger — Guía rápida

`task-ledger` guarda una ficha Markdown por bug, feature, tarea o idea en un registro local, para completarla y
retomarla sin la conversación original. Formaliza el trabajo; no lo ejecuta.

Guía completa en inglés: [USER-GUIDE.md](./USER-GUIDE.md). Contrato de la ficha:
[task-contract.md](./skills/tl-task/references/task-contract.md).

## Skills

- **`tl-task`:** init, capturar, buscar, formalizar/actualizar, cerrar, reabrir, listar, exportar.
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
  principal con su procedencia; la secundaria lleva `duplicate_of` y sigue abierta.
- **Impacto:** "tl-impact TL-001" devuelve Evidence / Hypotheses / Not verified sin escribir nada. Para
  guardarlo: "guardá ese análisis en TL-001" → `impact.md` + `refs` con `kind: impact`.
- **Exportar:** «Exportá TL-001». Devuelve un Markdown con título, objetivo principal y descripción,
  que empieza con un resumen. Al llegar a `ready`, la skill ofrece la exportación una vez.
  Si pedís guardarla, queda en `drafts/`. El enlace del tracker va a `refs` con `kind: tracker`.
  El estado local se conserva.
- **Cerrar:** solo cuando lo pedís, sin exigir PR. Advierte si queda una comprobación pendiente.

## Formato de exportación

En `init` podés guardar `export_format: generic` o `export_format: jira`. Si omitís la preferencia,
se usa el formato genérico. «Exportá TL-001 para Jira» aplica el formato solo a esa salida.
«Usá Jira como formato de exportación por defecto» guarda la preferencia del proyecto.

En Jira, pegá el título en Título y el objetivo más la descripción en Descripción.

## Backlog opcional

> “Armá `backlog-invoices.md` con estos pedidos. Conservá sus condiciones, revisá qué cubren las fichas existentes y mostrame la propuesta antes de guardar”.

Revisá la descripción propuesta y el siguiente paso de cada pedido antes de guardar. Podés usar
`backlog.md` para la lista general o nombrar otra. Las listas se guardan en `backlog/`, junto a `tasks/`.
Si indicás una ruta explícita, podés guardar la lista antes de inicializar el registro.

`Pending` reúne los pedidos que requieren una acción. Cuando promociones un pedido o confirmes que ya
tiene un TL, pasa a `Registered` con su texto validado y el enlace. Una ficha `draft` alcanza. Los pedidos
cubiertos o que decidas rechazar quedan en `Resolved` con el resultado.

## Estados

`draft` (incompleta o esperando decisión) · `ready` (lista para trabajar, no validada) · `closed` (inactiva, no
implica que todo pasó). Reglas de `ready` por tipo en el contrato.

## Qué no hace

No sincroniza ni escribe en trackers, no corre pruebas ni reviews, no abre PRs, no invoca otros harnesses, no
usa `priority`, y usa Git solo local, de lectura y cuando aporta.
