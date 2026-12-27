import { assert, git, load } from "./helpers.mjs";

assert.equal(git("diff", "--cached", "--name-only"), "");
assert.equal(git("diff", "--name-only"), "src/cart-view.js\nsrc/cart.js\nsrc/search.js");
const { renderCart } = await load("src/cart-view.js");
assert.match(renderCart({ items: [{ unitCents: 100, quantity: 3 }] }), /Your cart \(3\)/);
