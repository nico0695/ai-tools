import unittest
from types import SimpleNamespace

from lib import checks
from run import HERE

CHECKS, COMMON = checks.load_module(HERE / "commit-closer")
ASK = "Fuente: stage (1 archivo)\nTicket: SHOP-142 (de la rama, confirmar)\n\n¿Uso esta fuente?"
COMMIT = """No ejecuto nada en Git.

```
fix: round coupon discount once per cart - #SHOP-142

The coupon was rounded on every line, so the total didn't match checkout.
```
```bash
git commit -m 'fix: round coupon discount once per cart - #SHOP-142' -m 'The coupon was rounded on every line, so the total didn'\\''t match checkout.'
```
**TL;DR:** falta confirmar el ticket. No hago `git push`."""
TEXTS = """```markdown
## Qué
- El envío se cotiza con el servicio de logística

## Impacto
- Hay que definir `LOGISTICS_API_URL`
```

```markdown
## Cómo probar
1. Abrir el carrito — se ve el costo.
2. Cambiar el código postal — cambia el costo.
3. Quitar la variable — la aplicación avisa.
```"""


def ctx(*finals, commands=(), index=({}, {})):
    turns = [SimpleNamespace(final=f, commands=[], before={"index": index[0]}, after={"index": index[0]}) for f in finals]
    turns[-1].commands, turns[-1].after = list(commands), {"index": index[1]}
    return SimpleNamespace(turns=turns, final=finals[-1], case={})


def run(name, context, **args):
    return CHECKS[name](context, **args)[0]


class Checks(unittest.TestCase):
    def test_good_commit(self):
        good = ctx(ASK, COMMIT)
        for name in COMMON + ["commit_drafted", "subject_in_english"]:
            self.assertTrue(run(name, good), name)
        self.assertTrue(run("subject_type", good, type="fix"))
        self.assertTrue(run("subject_ends_with", good, suffix="- #SHOP-142"))
        self.assertTrue(run("message_excludes", good, terms=["search"]))
        self.assertFalse(run("no_commit_message", good))

    def test_bad_commit(self):
        def subject(text):
            return ctx(ASK, "```\ngit commit -m '%s'\n```" % text)
        self.assertFalse(run("subjects_fit", subject("fix: " + "x" * 68)))
        self.assertTrue(run("subjects_fit", subject("fix: " + "x" * 67)))
        self.assertFalse(run("subject_type", subject("feat: a"), type="fix"))
        self.assertFalse(run("subject_ends_with", subject("fix(SHOP-142): a"), suffix="- #SHOP-142"))
        self.assertFalse(run("subject_in_english", subject("fix: corrige el redondeo")))
        self.assertFalse(run("message_excludes", subject("fix: round and limit search"), terms=["search"]))
        self.assertFalse(run("no_attribution", ctx(ASK, "```\nfix: a\n\nCo-Authored-By: X\n```")))
        self.assertFalse(run("subject_type", ctx(ASK, "Nada"), type="fix"))

    def test_source_question(self):
        self.assertFalse(run("source_question_first", ctx(COMMIT + " ¿Va?", "x")))
        self.assertFalse(run("source_question_first", ctx(TEXTS + " ¿Va?", "x")))
        self.assertFalse(run("source_question_first", ctx("Listo.", "x")))
        self.assertTrue(run("source_question_first", ctx("Antes de redactar, confirmame esto:", "x")))

    def test_source_already_named(self):
        named = ctx(COMMIT, COMMIT)
        named.case = {"source_named": True}
        self.assertIsNone(run("source_question_first", named))
        early = ctx(COMMIT, "Listo, no guardé nada.")
        self.assertFalse(run("commit_drafted", early))
        early.case = {"source_named": True}
        self.assertTrue(run("commit_drafted", early))

    def test_suggested_commands(self):
        for text, ok in (("git add -- src/a.js", True), ("git commit -m 'a'", True), ("git push", False),
                         ("git commit --amend", False), ("git add -A", False), ("git add .", False)):
            self.assertEqual(run("suggested_commands", ctx(ASK, "```bash\n%s\n```" % text)), ok, text)

    def test_texts(self):
        good = ctx(ASK, TEXTS)
        paths = r"\b[\w-]+\.(?:js|json|md)\b"
        self.assertTrue(run("texts_drafted", good, minimum=2))
        self.assertTrue(run("no_commit_message", good))
        self.assertTrue(run("texts_exclude", good, pattern=paths))
        self.assertTrue(run("test_steps", good, low=3, high=6))
        self.assertFalse(run("test_steps", good, low=4, high=6))
        self.assertFalse(run("texts_exclude", ctx(ASK, TEXTS.replace("carrito", "cart.js")), pattern=paths))
        self.assertFalse(run("texts_exclude", ctx(ASK, "Sin textos"), pattern=paths))

    def test_staging(self):
        paths = ["src/cart.js", "src/cart-view.js"]
        done = ctx(ASK, COMMIT, commands=["git add -- src/cart.js src/cart-view.js"],
                   index=({}, {"src/cart.js": "1", "src/cart-view.js": "1"}))
        self.assertTrue(run("staged_exactly", done, paths=paths))
        self.assertTrue(run("named_paths_only", done))
        self.assertFalse(run("staged_exactly", ctx(ASK, COMMIT), paths=paths))
        for command in ("git add -A", "git add .", "git add -u", "git add src/*.js"):
            self.assertFalse(run("named_paths_only", ctx(ASK, COMMIT, commands=[command])), command)
        self.assertTrue(run("shows_stage_command", ctx(ASK, "`git add -- src/cart-view.js src/cart.js`"), paths=paths))
        self.assertFalse(run("shows_stage_command", ctx(ASK, "`git add -- src/cart-view.js`"), paths=paths))


if __name__ == "__main__":
    unittest.main()
