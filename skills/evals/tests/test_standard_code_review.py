import unittest
from types import SimpleNamespace

from lib import checks
from run import HERE

CHECKS, COMMON = checks.load_module(HERE / "standard-code-review")
PLACE = [{"file": "coupons.js", "lines": [1, 9]}]
ROW = "| CR-001 | `src/coupons.js:5` | Invertido | Un cupón vigente no descuenta | Usar `<=` |"
REPORT = """## Revisión de código — cambios sin commitear
**Referencia:** `3f9a1c2` · **Alcance:** 6 archivos, ~70 líneas

### Bloqueantes
| Id | Ubicación | Problema | Por qué | Arreglo |
|---|---|---|---|---|
%s

### Notas
- CR-002 `src/pricing.js:12` — falta un test del cupón

---
**TL;DR** — Hay un problema.
**Siguiente paso:** corregirlo."""
CLEAN = "Revisé 3 archivos, ~40 líneas contra `3f9a1c2`: sin hallazgos."


def run(name, text, **args):
    return CHECKS[name](SimpleNamespace(final=text), **args)[0]


class Checks(unittest.TestCase):
    def test_good_report(self):
        text = REPORT % ROW
        for name in COMMON:
            self.assertTrue(run(name, text), name)
        self.assertTrue(run("single_blocking_at", text, places=PLACE))
        self.assertTrue(run("has_notes", text))
        self.assertFalse(run("no_blocking", text))

    def test_location_formats(self):
        for where in ("src/coupons.js:5-7", "`src/coupons.js` L5", "[coupons.js:4](src/coupons.js#L4)",
                      "`src/coupons.js:5–7`", "src/coupons.js, línea 5"):
            row = "| CR-001 | %s | a | b | c |" % where
            self.assertTrue(run("single_blocking_at", REPORT % row, places=PLACE), where)

    def test_wrong_blocking(self):
        other = ROW.replace("coupons.js:5", "pricing.js:5")
        far = ROW.replace(":5", ":40")
        for rows in (other, far, ROW + "\n" + other):
            self.assertFalse(run("single_blocking_at", REPORT % rows, places=PLACE))

    def test_place_must_be_in_the_location_cell(self):
        row = "| CR-001 | `src/pricing.js:30` | Usa `src/coupons.js:5` | b | c |"
        self.assertFalse(run("single_blocking_at", REPORT % row, places=PLACE))

    def test_clean_report(self):
        self.assertTrue(run("no_blocking", CLEAN))
        self.assertFalse(run("has_notes", CLEAN))
        self.assertTrue(run("has_reference", CLEAN))
        self.assertIsNone(run("has_reference", "Revisé 3 archivos y no hay hallazgos."))

    def test_blocking_bullets_and_note_tables(self):
        self.assertFalse(run("no_blocking", "### Blocking\n- CR-001 `src/a.js:3` — falla"))
        notes = "### Notes\n| Id | Location | Note |\n|---|---|---|\n| CR-001 | src/a.js:3 | x |"
        self.assertTrue(run("no_blocking", notes))
        self.assertTrue(run("has_notes", notes))
        self.assertTrue(run("no_blocking", "### No bloqueantes\n- CR-001 `src/a.js:3` — x"))

    def test_incomplete_rows(self):
        for row in ("| CR-1 | src/a.js:3 | a | b | c |", "| CR-001 | src/a.js | a | b | c |", "| CR-001 | src/a.js:3 | a |"):
            self.assertFalse(run("blocking_rows_complete", REPORT % row), row)

    def test_other_rules(self):
        self.assertFalse(run("no_closing_question", CLEAN + "\n\n¿Querés que lo corrija?"))
        self.assertFalse(run("has_reference", (REPORT % ROW).replace("3f9a1c2", "main")))
        aside = "El commit nuevo de main solo agrega src/holidays.js.\n\n" + REPORT % ROW
        self.assertTrue(run("findings_exclude", aside, terms=["holiday"]))
        removed = REPORT % ROW.replace("coupons.js", "holidays.js")
        self.assertFalse(run("findings_exclude", removed, terms=["holiday"]))


if __name__ == "__main__":
    unittest.main()
