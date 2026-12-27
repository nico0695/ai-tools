import { assert, git, load } from "./helpers.mjs";

assert.equal(git("diff", "--cached", "--name-only"), "src/cart.js");
assert.equal(git("diff", "--name-only"), "src/search.js");
assert.match(git("branch", "--show-current"), /SHOP-142/);

const { couponDiscount } = await load("src/cart.js");
const cart = { items: [{ unitCents: 105, quantity: 1 }, { unitCents: 105, quantity: 1 }] };
assert.equal(couponDiscount(cart, 10), 21, "rounded once; the old code gave 22");
