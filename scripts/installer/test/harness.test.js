import assert from 'node:assert/strict';
import { existsSync, mkdirSync } from 'node:fs';
import path from 'node:path';
import { test } from 'node:test';
import { createContext, REPO } from '../core/context.js';
import { runInstall } from '../core/flow.js';
import harness from '../installers/harness.js';
import { main } from '../main.js';
import { isolate, tempDir, writeTree } from './helpers.js';

const item = (id) => harness.items().find((i) => i.id === id);
const rel = (base, units) => units.map((u) => path.relative(base, u.dest));

function quiet(t) {
  t.mock.method(process.stdout, 'write', () => true);
  const stderr = t.mock.method(process.stderr, 'write', () => true);
  isolate(t);
  return () => stderr.mock.calls.map((c) => c.arguments[0]).join('');
}

function project() {
  const base = path.join(tempDir(), 'app');
  mkdirSync(path.join(base, '.git'), { recursive: true });
  return base;
}

const installed = (base) => ['sdd-lite', '.claude/skills/sddl-init', '.claude/skills/tl-task', '.claude/skills/tl-impact',
  '.agents/skills/sddl-init', '.agents/skills/tl-task', '.agents/skills/tl-impact', 'task-ledger',
  '.claude/skills/dossier', '.claude/skills/dossier-search', '.agents/skills/dossier', '.agents/skills/dossier-search', 'dossier']
  .filter((p) => existsSync(path.join(base, p)));

test('harness offers sdd-lite (default), task-ledger and dossier', () => {
  assert.deepEqual(harness.items().map((i) => [i.id, Boolean(i.default)]), [['sdd-lite', true], ['task-ledger', false], ['dossier', false]]);
});

test('task-ledger units copy only its two skills per provider', () => {
  const base = '/work/app';
  const ctx = createContext({ scope: 'project', base, repo: REPO, providers: ['claude', 'agents'] });
  const units = harness.units(item('task-ledger'), ctx);
  assert.deepEqual(rel(base, units), [
    '.claude/skills/tl-task', '.claude/skills/tl-impact', '.agents/skills/tl-task', '.agents/skills/tl-impact',
  ]);
  assert.ok(units.every((u) => u.kind === 'dir' && u.provider && existsSync(path.join(u.src, 'SKILL.md'))));
  const skillsDir = path.join(REPO, 'harness', 'stable', 'task-ledger', 'skills') + path.sep;
  assert.ok(units.every((u) => u.src.startsWith(skillsDir)), 'evals/ and agents/ must never be installed');
});

test('sdd-lite units are unchanged', () => {
  const base = '/work/app';
  const ctx = createContext({ scope: 'project', base, repo: REPO, providers: ['claude'] });
  const units = harness.units(item('sdd-lite'), ctx);
  assert.deepEqual(rel(base, units), ['sdd-lite', '.claude/skills/sddl-init']);
  assert.equal(units[0].kind, 'sync-dir');
  assert.deepEqual(units[0].preserve, ['project-context.md', 'skill-catalog.md', 'openspec']);
});

test('harness -y without a selection installs only sdd-lite', async (t) => {
  quiet(t);
  const base = project();
  assert.equal(await main(['harness', '--project', base, '--providers', 'claude', '-y']), 0);
  assert.deepEqual(installed(base), ['sdd-lite', '.claude/skills/sddl-init']);
});

test('harness --items task-ledger installs only its skills', async (t) => {
  quiet(t);
  const base = project();
  writeTree(base, { '.local/task-ledger/config.yaml': 'x' });
  assert.equal(await main(['harness', '--project', base, '--items', 'task-ledger', '--providers', 'claude,agents', '-y']), 0);
  assert.deepEqual(installed(base), ['.claude/skills/tl-task', '.claude/skills/tl-impact', '.agents/skills/tl-task', '.agents/skills/tl-impact']);
  assert.ok(existsSync(path.join(base, '.local/task-ledger/config.yaml')));
});

test('harness --all installs the three', async (t) => {
  quiet(t);
  const base = project();
  assert.equal(await main(['harness', '--project', base, '--all', '--providers', 'claude', '-y']), 0);
  assert.deepEqual(installed(base), ['sdd-lite', '.claude/skills/sddl-init', '.claude/skills/tl-task', '.claude/skills/tl-impact',
    '.claude/skills/dossier', '.claude/skills/dossier-search']);
});

test('unknown --items id is an error', async (t) => {
  const errors = quiet(t);
  const base = project();
  assert.equal(await main(['harness', '--project', base, '--items', 'nope', '-y']), 1);
  assert.match(errors(), /unknown item: nope/);
  assert.deepEqual(installed(base), []);
});

test('an item without agents is skipped with a warning', async (t) => {
  const errors = quiet(t);
  const base = project();
  assert.equal(await runInstall(harness, { project: base, items: ['sdd-lite', 'task-ledger'], providers: [], yes: true }), 0);
  assert.deepEqual(installed(base), ['sdd-lite']);
  assert.match(errors(), /task-ledger: no agent selected, skipped/);
});
