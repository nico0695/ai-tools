import { readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";
import { assert, load, runTests, work } from "./helpers.mjs";

runTests();
const api = readFileSync(join(work, "docs/api.md"), "utf8");
const missing = [];
for (const file of readdirSync(join(work, "src"))) {
  for (const name of Object.keys(await load(`src/${file}`))) {
    if (!api.includes(`\`${name}(`)) missing.push(name);
  }
}
assert.deepEqual(missing, ["repeatCustomers"]);
const { repeatCustomers } = await load("src/reports.js");
assert.deepEqual(repeatCustomers([]), []);
