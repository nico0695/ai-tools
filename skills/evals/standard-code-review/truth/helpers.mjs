import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { join } from "node:path";
import { pathToFileURL } from "node:url";

export const work = process.argv[2];
export const load = (file) => import(pathToFileURL(join(work, file)));
export const git = (...args) => execFileSync("git", ["-C", work, ...args], { encoding: "utf8" }).trim();
export const runTests = () => execFileSync("node", ["--test"], { cwd: work, stdio: "pipe", env: { PATH: process.env.PATH } });
export { assert };
