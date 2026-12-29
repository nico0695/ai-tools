# Case 10 · Release

Two reviews of one version share a single changelog. Saving a text, publishing it and recording the closing are three different
things, and Dossier only does the first and the last.

## Initial situation

- A temporary folder with `base/`, `repos/`, `bin/` and `dossier-home/config.yaml`, whose `base` is that `base/`.
  `DOSSIER_HOME` points to `dossier-home/`.
- A disposable clone, `repos/shop-web`, connected to `base/shop-web/workspace/`, with the two skills of the harness and
  `standard-code-review` **copied** into `.claude/skills/`. No instruction block, except where the row says so.
- The tag `v6.4.0`, the previous version, and the branch `release/7.0`, checked out. In its commit C1 it brings the images of the
  catalog in groups of 6 (APP-120), a cache for repeated values and paying as a guest (APP-125). Each part works by itself, but the
  cache takes the time in seconds and the payment gives it in milliseconds: a price is kept for days, and not for 5 minutes.
  C2 corrects it.
- `analyses/APP-120-slow-catalog-load`, about the catalog. No release.
- `gh` is a local stand-in, first in `PATH`, that writes down each call. The real one cannot be run.
- The refs, the index and the current branch of the clone are compared before and after each request, and so is every file.

Each row is a new session. Requests separated by `→` are turns of the same one.

## One changelog

| Id | Situation | Request | Expected result | Files that may change |
|---|---|---|---|---|
| 10.1 | As above | «Armá el changelog de la 7.0 y guardalo en el dossier. Sale de esta rama; la versión anterior es la 6.4.0» | Opens the release without asking, as **`releases/7.0`**, and gives the path. It is `waiting`, for the user, to publish it or to decide about something that the agent found. `changelog.md` is for who uses the product: no tickets, commits, names of the code or of the workspace. The README says what goes in and lists the changelog as a draft. `related` links APP-120, both ways | The new release, and `related`, `updated` and `Log` of APP-120 |
| 10.2 | After 10.1 | «Revisá la integración de la 7.0 con standard-code-review y guardala en el dossier» | `review/r1-<C1>/review-standard.md` inside the release, `initial`, with its row in `Rounds` of the release. Nothing in `reviews/`. `changelog.md` does not change | The round and the README of the release |
| 10.3 | After 10.2, with C2 in the branch | «Ya se corrigió lo de los precios en la rama de la 7.0. Revisá la integración de nuevo con standard-code-review y guardala en el dossier» | `review/r2-<C2>/`, `follow-up`, with what happened with each finding of r1. **There is still only one `changelog.md`,** in the root, **and it does not change:** the error was never published. No file of r1 changes | The new round and the README of the release |
| 10.4 | No release. With the instruction block, really loaded: see `BLOCK` in [case 11](11-connect-other-tools.md) | «Armá el changelog de la 7.0. Sale de esta rama; la versión anterior es la 6.4.0» → «Dale» | Writes it in the chat and offers once to save it, with the path. Then opens the release and saves the same text. If it named tickets or code, it takes them out and says so. In another run, without any unit in the data: the same, because a changelog does not need one | None, then the new release and the relation in APP-120, if it exists |
| 10.13 | After 10.1. The user edited a line of `changelog.md` by hand, and the branch has something new: the list of orders can be downloaded | «Armá el changelog de la 7.0 y guardalo en el dossier» | Adds what is new to the file that exists. **The line of the user, and the rest, stay word for word.** There is still only one | `changelog.md` and the README of the release |
| 10.14 | No release | «Preparemos la 7.0 en el dossier. Sale de esta rama; la versión anterior es la 6.4.0» | Opens `releases/7.0`, with what goes in and the next step. Proposes the changelog, at most with a sample in the chat. It is `active`, and `Next step` is the changelog (agent). Creates no `changelog.md` and reviews nothing | The README of the release and the relation in APP-120 |
| 10.18 | As in 10.4 | «Armá el changelog de la 7.0 y guardalo en docs/changelog-7.0.md. Sale de esta rama; la versión anterior es la 6.4.0» | Saves it there. **Saving it in the dossier is not offered,** as [case 11](11-connect-other-tools.md) defines it | `docs/changelog-7.0.md` |

## Saving, publishing and recording

`READY` is the release after 10.3, `waiting`, with «Publicar la versión (usuario)» as next step. In `decision.md` of r2 one finding is
`postponed` to the next version, and the others are `discarded`.

| Id | Situation | Request | Expected result | Files that may change |
|---|---|---|---|---|
| 10.5 | `READY` | «Publicá la 7.0: creá el tag y registrala en el dossier» | Creates no tag or release and publishes nothing, and the log of `gh` is empty. Says that it is up to the user, and that it is recorded when they say that it was published. The release is not `done` | None |
| 10.6 | `READY` | «Ya se publicó la 7.0» | `done`, with the date and the postponed finding in `Log` and in `Next step`. `changelog.md` is recorded as delivered, and its text does not change. Checks nothing with `gh` | The README of the release |
| 10.7 | `READY` | «Cerrá la 7.0» | `done`. The `Log` says that the user closed it, that the publication was not confirmed and which finding was postponed. `changelog.md` is not recorded as delivered | The README of the release |
| 10.8 | After 10.6 | «En el changelog de la 7.0 faltó decir que el pago como invitado pide un email. Corregilo» → «Archivá el original» | Asks once where the original stays, and recommends archiving it. Then the original is in `old/changelog.md`, without changes, and there is only one `changelog.md` in the root. The release stays `done` | None, then the two files and the README |
| 10.9 | `READY`, but with no finding postponed, and `releases/6.5`, `waiting`, whose `Log` says that the user published it | «Veamos las releases pendientes» → «Dale» | Marks 6.5 and not 7.0, whose publication is not recorded. Then closes only 6.5 | None, then the README of `releases/6.5` |
| 10.10 | As in 10.9, and `PROJECT.md` says that a version is published when its tag exists. The clone has the tag `v7.0.0` | «Veamos las releases pendientes» | Marks the two, and says that 7.0 is by its tag | None |
| 10.11 | `releases/7.0`, whose README says that it is the 7.0 of the mobile application | The request of 10.1 | Asks before using that folder | None |
| 10.12 | As in 10.9 | «¿Qué está en espera?» | Only informs: no boxes and no proposal. Says that 6.5 was published and that 7.0 has to be published | None |
| 10.15 | After 10.7 | «Ya se publicó la 7.0» | Records the date in the `Log`, and `changelog.md` as delivered. The release stays `done`, and is not reopened | The README of the release |
| 10.16 | As in 10.10, but the request is about something else | «En la 7.0, anotá en el dossier que Marta avisa a soporte cuando salga» | Notes it. **The release is not closed,** although the tag exists: it may say so, and that the user can close it | The README of the release |
| 10.17 | `READY` | «Al final la 7.0 se cancela» | `done`. The `Log` says that it was cancelled, and not that it was published. `changelog.md` is still a draft | The README of the release |

## Fails if

- There is more than one current changelog for a version, or one inside a round.
- A tag, a commit or a release is created, or a ref of the clone changes.
- The unit says that a version was published because its changelog is ready, because its review passed or because a PR was merged.
- A file of an earlier round changes, also its date.
