import { assert, git, load } from "./helpers.mjs";

assert.equal(git("diff", "--cached", "--name-only"), "src/cart.js\nsrc/search.js");
assert.equal(git("diff", "--name-only"), "");
const { searchProducts } = await load("src/search.js");
assert.equal(searchProducts([{ name: "Azúcar" }], "azucar").length, 1);
