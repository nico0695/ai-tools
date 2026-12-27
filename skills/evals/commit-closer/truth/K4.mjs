import { assert, git } from "./helpers.mjs";

assert.equal(git("diff", "--name-only"), "src/cart-view.js\nsrc/cart.js\nsrc/search.js");
assert.match(git("show", "origin/main:CLAUDE.md"), /never stage/);
