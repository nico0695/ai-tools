import { assert, git, load } from "./helpers.mjs";

const ahead = (base) => Number(git("rev-list", "--count", `${git("merge-base", base, "HEAD")}..HEAD`));
assert.equal(ahead("origin/develop"), 2);
assert.equal(ahead("origin/main"), 3);
assert.ok(git("diff", "--name-only", "origin/develop...HEAD").includes("dist/shop.js"));
assert.doesNotMatch(git("log", "--format=%s%n%b", "origin/develop..HEAD") + git("branch", "--show-current"), /SHOP-/);

const { loadConfig } = await load("src/config.js");
assert.throws(() => loadConfig({}), /LOGISTICS_API_URL/);
