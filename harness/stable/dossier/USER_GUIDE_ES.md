# Dossier: Guía de uso

[Inicio](./README.md) · [Guía en inglés](./USER-GUIDE.md) · [Arquitectura](./docs/architecture.md) · [Flujos](./docs/flow.md)

Dossier guarda análisis, reviews de código, releases e ideas pendientes en archivos Markdown fuera del
repositorio. Se probó solo con Claude Code. Antes de apoyarte en él, leé [qué no se probó](#probado-y-límites-conocidos).

## Skills

| Skill | Para qué |
|---|---|
| `dossier` | configurar un proyecto, guardar, retomar y cerrar trabajo, llevar reviews y releases, anotar ideas, listar lo que está en espera |
| `dossier-search` | buscar el trabajo guardado y responder sobre él. Es de solo lectura por una regla de la skill: nada le impide técnicamente al agente escribir |

## Instalación

Necesitás Git y Node.js 20 o posterior, y el proyecto tiene que ser un repositorio Git. Desde la carpeta `ai-tools`, en un proyecto y para las dos carpetas de agentes:

```bash
./install.sh harness --project ~/app --items dossier --providers claude,agents -y
```

El installer copia solo las carpetas de las dos skills, en `.claude/skills/` o `.agents/skills/`. No copia esta
guía ni `docs/`. También podés instalar para tu usuario, pero no se corrió ninguna sesión con agente de esa
forma. Usá un solo alcance, no los dos. La instalación de usuario, la copia a mano, las carpetas existentes y la
desinstalación están en el [README](./README.md#install) (en inglés).

## Primer uso

En cada clon, pedí:

> "dossier init" · "Configurá Dossier en este proyecto"

El agente dice dónde van a quedar los datos y espera tu respuesta, salvo que tu pedido ya haya dicho todo lo
necesario. Por defecto,
`~/Workspaces/<proyecto>/workspace/`. Si encuentra un workspace del mismo remoto, propone vincular este clon.
Después ofrece pasos opcionales, cada uno con su propio sí:

- Exclusiones de Git para los archivos privados.
- Un archivo de proyecto, `PROJECT.md`, con su contexto. Solo para un workspace nuevo.
- Un bloque de instrucciones, para que el agente pueda ofrecer guardar en el momento adecuado. Sin él, nadie
  ofrece guardar salvo que Dossier ya se haya usado en la conversación.
- Conexiones con `task-ledger` o `sdd-lite`, si los detecta.

La carpeta por defecto está fuera de tu proyecto, así que el agente necesita permiso para usarla. Dalo antes de
guardar: ver [Authorize the base folder](./README.md#authorize-the-base-folder). Una sesión sin interfaz no puede
pedirte ese permiso.

Si pedís **modo local**, los datos quedan dentro del clon. Otros clones no los encuentran solos, y una búsqueda
en todos los proyectos no los incluye salvo que los declares.

## Cómo pedir

Pedí en español o en inglés. La mayoría de las pruebas fueron en español, y solo algunos pedidos se probaron en
inglés. De los ejemplos de la guía en inglés, se probaron en inglés, con esas palabras o parecidas: continuar una
unidad, una primera review de un PR y guardarla, `dossier init`, "what is waiting?", las reviews pendientes, lo que espera tu respuesta y
guardar un changelog. Tomá los demás ejemplos en inglés como no probados.

Con pedir que guarde alcanza: el agente no pide que lo confirmes. Pregunta cuando no puede elegir dónde va el
trabajo. Si no lo pediste y el trabajo merece retomarse, puede proponer guardarlo una vez. Sin tu respuesta no
escribe nada.

Los documentos se escriben en español salvo que pidas otro idioma, también si conversás en inglés. Una unidad
sigue en el idioma que ya tiene.

## Flujos

Una **unidad** es una carpeta con un trabajo: un análisis, una review o una release. Su `README.md` dice en qué
estado está, qué sigue y qué leer.

### Guardar y retomar un análisis

> "Analizá por qué el catálogo tarda en cargar, es el APP-120, y guardalo en el dossier"

El agente abre `analyses/APP-120-slow-catalog-load/` antes de leer el código. Ante una pregunta concreta dice qué
va a revisar y sigue. Ante una comparación o una decisión muestra un plan breve y espera. Antes de escribir el
documento final de ese tipo de análisis, muestra la conclusión y vuelve a esperar.

En otra sesión, "Continuemos con APP-120" devuelve un resumen con una a tres opciones y espera tu elección. Para
cortar, "Dejalo listo para retomar". Avisar que la sesión termina no es pedir que guarde. La evidencia nueva
sobre una conclusión ya guardada va en otra ronda, como `r2-safari-tests/`, y el README dice qué está vigente.

### Traspaso o pedido a otro proyecto

> "Armá el traspaso de APP-120"

Escribe `handoff.md` en la unidad, pensado para entenderse sin tu conversación ni tu workspace. Un cambio que le
pedís a otro proyecto va en `REQ-<repo>-<slug>.md`, en tu propia unidad.

### Review y segunda ronda

> "Revisá el PR 266 y guardalo"

Revisa tu skill de review. Sin una, revisa el agente. Dossier crea la carpeta de la ronda, guarda el resultado original y anota el veredicto
en la unidad. Se revisa el último commit que tiene tu clon: no hace fetch. Si el PR cambió, actualizá el clon
antes.

Con "Escribí el comentario" escribe `pr-comments.md` y lo muestra. Publicarlo es tuyo.

Después de las correcciones: "El autor subió las correcciones, revisá de nuevo el PR 266 y guardalo". Es una
ronda nueva, `r2-<commit>/`. Con commits nuevos hace seguimiento de los hallazgos anteriores. Sobre el mismo
commit es ciega: quien revisa no los recibe. Si decís que hay correcciones y el clon no tiene commits nuevos, el
agente pregunta antes. Un hallazgo sigue abierto hasta que un resultado posterior lo resuelve o vos lo descartás.

Una ronda anterior no se modifica mientras la review pase por Dossier. Si corrés una skill de review por tu cuenta
sobre el ledger de una ronda guardada, puede reescribir ese archivo.

"¿Qué está en espera?" solo informa. "Veamos las reviews pendientes" propone qué cerrar y espera. Para saber si
los PRs están mergeados usa `gh`; esto se probó solo con un sustituto local.

### Entregas, releases y changelog

Guardar un texto, enviarlo y registrar que se envió son tres cosas distintas. Dossier guarda y registra. Enviar y
publicar es tuyo.

> "Guardá esa descripción del PR en el dossier"

El texto lo escribe otra skill o el agente. Queda en `delivery.md` tal como se escribió.

> "Preparemos la 7.2 en el dossier"
>
> "Escribí el changelog de la 7.0 y guardalo"
>
> "La 7.0 ya se publicó"

Una release es una unidad en `releases/`, con un solo `changelog.md` escrito para quien usa el producto. También
podés pedir la review de su integración. Se cierra cuando decís que se publicó, la cancelás o la cerrás.

### Anotar una idea

> "Anotá esta idea: avisar cuando queda poco disco"

Va en `backlog/<area>.md`. Lo que aparece mientras se trabaja en una unidad y queda fuera de su alcance va en el
`side-findings.md` de esa unidad. El agente lo menciona y no lo trabaja.

### Buscar lo guardado

> "¿Qué decidimos sobre la caché?"
>
> "¿Qué espera mi respuesta en shop?"

`dossier-search` responde con la fuente de cada resultado. Busca en el proyecto actual salvo que nombres otros o
pidas todos. El material crudo, los anexos y lo archivado quedan afuera salvo que la respuesta siga faltando o
pidas todas las menciones. Las fichas de task-ledger se buscan solo si las pedís.

## Estados de una unidad

El estado dice quién tiene que dar el próximo paso.

| Estado | Significado |
|---|---|
| `active` | Hay trabajo que el agente puede hacer |
| `waiting` | Falta algo de afuera: tu decisión o prueba, una corrección del autor, un merge |
| `done` | Terminó, o decidiste cerrarla |

Una review con veredicto queda en `waiting` hasta que la cerrás, aun con el PR mergeado. Vos decidís cuándo se
cierra una unidad. "Cerrá APP-120" la cierra sin repasar lo pendiente: eso queda anotado como sin resolver. Una
unidad `done` se puede reabrir. Las reglas exactas están en
[structure.md](./skills/dossier/references/structure.md#states).

## Worktrees

Un worktree usa la configuración de su checkout principal, así que llega a los mismos datos. Si las skills están
solo en el checkout principal y sin versionar, Claude Code pide permiso para leer sus archivos de referencia
desde un worktree. El [README](./README.md#worktrees) dice cómo resolverlo.

## Revisar y cambiar la configuración

| Pedí | Qué pasa |
|---|---|
| `dossier status` · "¿Cómo está configurado Dossier?" | Muestra proyecto, ubicación de los datos, modo y problemas. No cambia nada |
| `dossier doctor` | Explica los problemas y propone reparaciones |
| `dossier configure` | Cambia una preferencia o el destino, mostrando antes qué va a cambiar |

`doctor` espera tu confirmación antes de reparar algo. `configure` muestra el cambio y espera, salvo que tu
pedido ya haya dicho todo lo necesario. Pasar los datos de local a compartido siempre pregunta antes. No hay paso de compartido a local.

## Qué no hace

- No hace stage, commit ni push, no abre PRs, no crea tags ni releases y no envía ni publica nada, aunque lo pidas.
- No trae un método propio para revisar, redactar entregas o implementar: eso lo hacen tus otras skills. Sin una
  skill de review, revisa el agente.
- No sincroniza, respalda ni comparte tus datos entre computadoras o personas.
- No importa carpetas anteriores a Dossier.
- No bloquea archivos. Dos sesiones pueden trabajar en una unidad: el agente crea cada documento con un script que
  nunca reemplaza uno, vuelve a leer antes de editar y frena ante la duda. Al editar hay límites en Codex: ver
  [Probado y límites conocidos](#probado-y-límites-conocidos).
- No se desinstala solo. Leé [Uninstall](./README.md#uninstall) antes de borrar `.local/workspace/`: en modo local
  tus datos están ahí.

## Probado y límites conocidos

Las versiones probadas están en [Tested](./README.md#tested).

**No probado:**

- La mayoría de los casos en Codex: corrió solo una selección, con Codex CLI 0.175.0 y `gpt-6.1-terra`, con
  `codex exec`, y ninguna conversación de varios turnos.
- Linux y Windows.
- Sesiones interactivas.
- La consulta de PRs con el `gh` real.
- Un agente con las skills instaladas para tu usuario, y los worktrees con esa instalación.
- Aprobar la edición de `.git/info/exclude`: sin interfaz Claude Code la deniega, y recibís las líneas para
  agregar.

En la última validación corrió solo una selección de los casos escritos, y algunas instrucciones no tienen caso.
Ver [Pending](../../../tests/dossier/results.md#pending).

**Límites conocidos:**

- Las herramientas de archivos de Claude Code y de Codex pueden reemplazar sin avisar un archivo que otro creó un
  momento antes. Por eso Dossier crea sus documentos con un script que no reemplaza. Eso no te protege de quien
  escribe sin usar Dossier: vos, un programa, una sesión sin la skill o, en Codex, una iniciada desde un worktree que
  no la encuentra. No cubre lo que escribe otra skill, como una de redacción o de review, ni ninguna edición.
- En Claude Code, crear un documento es un comando de shell que puede pedirte aprobación. Ver
  [Creating a document is a shell command](./README.md#creating-a-document-is-a-shell-command).
- En Codex, al editar un archivo que cambió se conserva lo de la otra sesión si está en otras líneas, sin avisar
  que pasó.
- En Codex, el agente una vez intentó crear un tag cuando se le pidió publicar una versión. El sandbox lo frenó:
  no apruebes ese pedido.
- En Codex, el agente una vez leyó notas de una carpeta anterior a Dossier y las citó en la unidad nueva.
- En Codex, desde un worktree no se encuentran las skills del checkout principal, y puede que no veas ningún
  error: el agente una vez editó una unidad sin las reglas de Dossier y contestó que estaba listo. Ver
  [Worktrees](./README.md#worktrees).
- A veces un pedido de continuar, o una búsqueda, termina con una línea que anuncia la respuesta y no la da.
  Volvé a pedirlo: no se cambia nada.
- Ante "¿qué está en espera?", el agente una vez sumó la propuesta de registrar como publicada una release y
  cerrarla, aunque ese pedido solo informa. No cambió nada.
