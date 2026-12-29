// Run with: node --test tests/dossier/scripts/*.test.mjs
// Every test works in its own temporary folder.

import assert from 'node:assert/strict';
import { spawn, spawnSync } from 'node:child_process';
import {
  chmodSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, realpathSync, rmSync, statSync, symlinkSync,
  writeFileSync,
} from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { test } from 'node:test';
import { fileURLToPath, pathToFileURL } from 'node:url';

const SCRIPT = fileURLToPath(new URL('../../../harness/stable/dossier/skills/dossier/scripts/new-file.mjs', import.meta.url));
const asRoot = process.getuid?.() === 0 && 'permissions do not apply to root';
const CONTENT = [
  '# Título con acentos: «señal»',
  '',
  '```sh',
  'echo "$HOME" `date` $(id) \'x\' \\n',
  '```',
  'EOF',
  'sin salto final',
].join('\n');

function folder(t) {
  const root = realpathSync.native(mkdtempSync(path.join(os.tmpdir(), 'dossier new-file ñ-')));
  t.after(() => rmSync(root, { recursive: true, force: true }));
  return root;
}

function run(args, input = CONTENT, cwd, nodeArgs = []) {
  const result = spawnSync(process.execPath, [...nodeArgs, SCRIPT, ...args], { cwd, input, encoding: 'utf8' });
  assert.equal(result.stderr, '');
  assert.equal(result.stdout.trim().split('\n').length, 1);
  return { code: result.status, ...JSON.parse(result.stdout) };
}

test('creates the file with exactly the given bytes', (t) => {
  const file = path.join(folder(t), 'un handoff.md');
  assert.deepEqual(run([file]), { code: 0, result: 'created', path: file });
  assert.deepEqual(readFileSync(file), Buffer.from(CONTENT));
});

test('does not touch a file that exists', (t) => {
  const file = path.join(folder(t), 'handoff.md');
  writeFileSync(file, 'of another session\n');
  const before = statSync(file);
  assert.deepEqual(run([file]), { code: 2, result: 'exists', path: file });
  assert.equal(readFileSync(file, 'utf8'), 'of another session\n');
  assert.equal(statSync(file).mtimeMs, before.mtimeMs);
});

test('a folder or a dangling link in that path counts as existing', (t) => {
  const root = folder(t);
  mkdirSync(path.join(root, 'taken.md'));
  symlinkSync(path.join(root, 'nowhere'), path.join(root, 'link.md'));
  assert.equal(run([path.join(root, 'taken.md')]).result, 'exists');
  assert.equal(run([path.join(root, 'link.md')]).result, 'exists');
  assert.deepEqual(readdirSync(root).sort(), ['link.md', 'taken.md']);
});

// Arguments for `node` that load a module replacing one function of `fs` before the script runs.
function patched(t, code) {
  const file = path.join(folder(t), 'patch.mjs');
  writeFileSync(file, `import fs from 'node:fs';\nimport { syncBuiltinESMExports } from 'node:module';\n${code}\nsyncBuiltinESMExports();\n`);
  return ['--import', pathToFileURL(file).href];
}

// Another writer gets in between anything the script checked and the moment it opens the file.
test('does not replace a file that appears right before it is opened', (t) => {
  const file = path.join(folder(t), 'handoff.md');
  const nodeArgs = patched(t, `
const { openSync, writeSync, closeSync } = fs;
fs.openSync = (target, ...rest) => {
  if (target === ${JSON.stringify(file)}) {
    const other = openSync(target, 'wx');
    writeSync(other, 'of another session\\n');
    closeSync(other);
  }
  return openSync(target, ...rest);
};`);
  assert.deepEqual(run([file], CONTENT, undefined, nodeArgs), { code: 2, result: 'exists', path: file });
  assert.equal(readFileSync(file, 'utf8'), 'of another session\n');
});

test('reports a file left incomplete by a failed write, and does not remove it', (t) => {
  const file = path.join(folder(t), 'handoff.md');
  const nodeArgs = patched(t, `
const { writeSync } = fs;
fs.writeFileSync = (descriptor) => {
  writeSync(descriptor, 'half');
  throw Object.assign(new Error('no space'), { code: 'ENOSPC' });
};`);
  assert.deepEqual(run([file], CONTENT, undefined, nodeArgs), { code: 1, result: 'error', reason: 'ENOSPC', path: file, partial: true });
  assert.equal(readFileSync(file, 'utf8'), 'half');
});

test('of several processes creating the same file, only one wins', async (t) => {
  const file = path.join(folder(t), 'race.md');
  const writers = Array.from({ length: 20 }, (_, index) => `writer ${index}\n`.repeat(2000));
  const children = writers.map(() => spawn(process.execPath, [SCRIPT, file], { stdio: ['pipe', 'pipe', 'inherit'] }));
  const results = children.map((child) => new Promise((resolve, reject) => {
    let out = '';
    child.stdout.on('data', (data) => { out += data; });
    child.on('error', reject);
    child.on('close', (code) => resolve({ code, result: JSON.parse(out).result }));
  }));
  // Each gets its content after all were started, so that they compete. They may still not open the file at the same
  // instant, and a script that checks and then opens can pass here: the test with the patched `openSync` catches it.
  children.forEach((child, index) => child.stdin.end(writers[index]));
  const done = await Promise.all(results);
  const winners = done.flatMap((one, index) => (one.result === 'created' ? [index] : []));
  assert.equal(winners.length, 1);
  assert.equal(done.filter((one) => one.result === 'exists' && one.code === 2).length, writers.length - 1);
  assert.equal(readFileSync(file, 'utf8'), writers[winners[0]]);
});

test('rejects a relative path, a missing folder and empty content, creating nothing', (t) => {
  const root = folder(t);
  writeFileSync(path.join(root, 'a-file'), 'x');
  const cases = [
    ['relative-path', ['handoff.md'], CONTENT],
    ['missing-folder', [path.join(root, 'no', 'handoff.md')], CONTENT],
    ['missing-folder', [path.join(root, 'a-file', 'handoff.md')], CONTENT],
    ['empty-content', [path.join(root, 'handoff.md')], ''],
    ['usage', [], CONTENT],
    ['usage', [path.join(root, 'two'), 'words.md'], CONTENT],
  ];
  for (const [reason, args, input] of cases) {
    const got = run(args, input, root);
    assert.deepEqual([got.code, got.result, got.reason], [1, 'error', reason]);
  }
  assert.deepEqual(readdirSync(root), ['a-file']);
});

test('reports a folder that cannot be written', { skip: asRoot }, (t) => {
  const locked = path.join(folder(t), 'locked');
  mkdirSync(locked);
  chmodSync(locked, 0o500);
  try {
    const got = run([path.join(locked, 'handoff.md')]);
    assert.deepEqual([got.code, got.result, got.reason], [1, 'error', 'not-writable']);
    assert.deepEqual(readdirSync(locked), []);
  } finally {
    chmodSync(locked, 0o700);
  }
});

test('writes nothing besides the requested file', (t) => {
  const root = folder(t);
  const data = path.join(root, 'data');
  mkdirSync(data);
  run([path.join(data, 'one.md')], CONTENT, root);
  assert.deepEqual(readdirSync(root, { recursive: true }).sort(), ['data', path.join('data', 'one.md')]);
});
