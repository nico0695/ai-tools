import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { chmodSync, cpSync, existsSync, lstatSync, mkdirSync, readdirSync, readFileSync, realpathSync, rmSync, symlinkSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { test } from 'node:test';
import { createContext, REPO } from '../core/context.js';
import { sameDir } from '../core/fsops.js';
import harness from '../installers/harness.js';
import { main, offeredInstallers, parseCli } from '../main.js';
import { captureOutput, isolate, listFiles, tempDir, terminal, writeTree } from './helpers.js';

const SKILLS = path.join(REPO, 'harness', 'stable', 'dossier', 'skills');
const packageIn = (...agents) => agents.flatMap((agent) => listFiles(SKILLS).map((f) => `${agent}/skills/${f}`)).sort();

function setup(t) {
  const home = isolate(t);
  const errors = t.mock.method(process.stderr, 'write', () => true);
  return { home, base: project(), errors: () => errors.mock.calls.map((c) => c.arguments[0]).join('') };
}

function silent(t) {
  let output = '';
  captureOutput(t, (text) => { output += text; });
  return () => output;
}

function project() {
  const base = path.join(realpathSync(tempDir()), 'app');
  mkdirSync(path.join(base, '.git'), { recursive: true });
  return base;
}

function enter(t, dir) {
  const cwd = process.cwd();
  process.chdir(dir);
  t.after(() => process.chdir(cwd));
}

// Without the destination, which the menu cuts to the width of the terminal.
const titles = (seen) => seen.menus.map((m) => m.split('\n')[0].replace(/ in .*/, ''));
const dataFiles = () => (existsSync(process.env.AI_TOOLS_HOME) ? listFiles(process.env.AI_TOOLS_HOME) : []);
const manifests = () => dataFiles().filter((f) => f.endsWith('manifest.json'))
  .map((f) => JSON.parse(readFileSync(path.join(process.env.AI_TOOLS_HOME, f), 'utf8')));
const snapshot = (root) => listFiles(root).map((f) => {
  const stat = lstatSync(path.join(root, f));
  return [f, stat.mtimeMs, stat.isSymbolicLink() ? 'link' : readFileSync(path.join(root, f), 'utf8')];
});

// Menu order: sdd-lite, task-ledger, dossier, all of them preselected.
const ONLY_DOSSIER = ['space', 'down', 'space', 'return'];
const ONLY_SDD_LITE = ['down', 'space', 'down', 'space', 'return'];
const ONLY_TASK_LEDGER = ['space', 'down', 'down', 'space', 'return'];
const OK = ['return'];

test('dossier units are its two skills, in both scopes', () => {
  const item = harness.items().find((i) => i.id === 'dossier');
  for (const scope of ['project', 'user']) {
    const ctx = createContext({ scope, base: '/base', repo: REPO, providers: ['claude', 'agents'] });
    const units = harness.units(item, ctx);
    assert.deepEqual(units.map((u) => path.relative('/base', u.dest)), [
      '.claude/skills/dossier', '.claude/skills/dossier-search', '.agents/skills/dossier', '.agents/skills/dossier-search',
    ]);
    assert.ok(units.every((u) => u.kind === 'dir' && path.dirname(u.src) === SKILLS));
  }
});

test('a project install writes the two whole skills and nothing else', async (t) => {
  const { home, base } = setup(t);
  silent(t);
  assert.equal(await main(['harness', '--project', base, '--items', 'dossier', '--providers', 'claude,agents', '-y']), 0);
  assert.deepEqual(listFiles(base), packageIn('.agents', '.claude'));
  assert.deepEqual(listFiles(home), []);
  for (const f of ['dossier/SKILL.md', 'dossier/references/setup.md', 'dossier/scripts/status.mjs', 'dossier-search/SKILL.md']) {
    assert.ok(existsSync(path.join(base, '.claude/skills', f)), f);
  }
  assert.ok(!listFiles(base).some((f) => /README|tests?\//i.test(f)));
});

test('a user install writes the two whole skills in the home folder and nothing else', async (t) => {
  const { home, base } = setup(t);
  silent(t);
  enter(t, base);
  assert.equal(await main(['harness', '--user', '--items', 'dossier', '--providers', 'claude,agents', '-y']), 0);
  assert.deepEqual(listFiles(home), packageIn('.agents', '.claude'));
  assert.deepEqual(listFiles(base), []);
});

test('--user --all and --user -y install only dossier', async (t) => {
  for (const flags of [['--all'], []]) {
    await t.test(flags.join(' ') || 'no selection', async (t) => {
      const { home } = setup(t);
      silent(t);
      assert.equal(await main(['harness', '--user', ...flags, '--providers', 'claude', '-y']), 0);
      assert.deepEqual(listFiles(home), packageIn('.claude'));
    });
  }
});

test('--user is a clear error for the other harnesses and installs nothing', async (t) => {
  for (const [items, named] of [['sdd-lite', 'sdd-lite'], ['task-ledger', 'task-ledger'], ['dossier,sdd-lite', 'sdd-lite'],
    ['sdd-lite,task-ledger', 'sdd-lite, task-ledger']]) {
    await t.test(items, async (t) => {
      const { home, errors } = setup(t);
      silent(t);
      assert.equal(await main(['harness', '--user', '--items', items, '--providers', 'claude', '-y']), 1);
      assert.match(errors(), new RegExp(`error: ${named} cannot be installed with --user \\(use --project PATH\\)`));
      assert.deepEqual(listFiles(home), []);
      assert.ok(!existsSync(process.env.AI_TOOLS_HOME));
    });
  }
});

test('without --user or --project, a non-interactive install goes to the current project', async (t) => {
  for (const [flags, expected] of [
    [[], ['sdd-lite', '.claude/skills/sddl-init']],
    [['--items', 'task-ledger'], ['.claude/skills/tl-task', '.claude/skills/tl-impact']],
    [['--items', 'dossier'], ['.claude/skills/dossier', '.claude/skills/dossier-search']],
  ]) {
    await t.test(flags.join(' ') || 'no selection', async (t) => {
      const { home, base } = setup(t);
      silent(t);
      enter(t, base);
      assert.equal(await main(['harness', ...flags, '--providers', 'claude', '-y']), 0);
      const roots = new Set(listFiles(base).map((f) => (f.startsWith('.') ? f.split('/').slice(0, 3).join('/') : f.split('/')[0])));
      assert.deepEqual([...roots].sort(), [...expected].sort());
      assert.deepEqual(listFiles(home), []);
    });
  }
});

test('the harness menu does not ask for the scope unless only dossier is chosen', async (t) => {
  for (const [name, keys] of [['sdd-lite', ONLY_SDD_LITE], ['task-ledger', ONLY_TASK_LEDGER], ['the three', OK]]) {
    await t.test(name, async (t) => {
      const { home, base } = setup(t);
      enter(t, base);
      const seen = terminal(t, [keys, OK, OK]);
      assert.equal(await main(['harness']), 0);
      assert.deepEqual(titles(seen), ['? Harness to install', '? For which agents?', '? Proceed?']);
      assert.equal(existsSync(path.join(base, 'sdd-lite')), name !== 'task-ledger');
      assert.equal(existsSync(path.join(base, '.claude/skills/tl-task')), name !== 'sdd-lite');
      assert.deepEqual(listFiles(home), []);
    });
  }
});

test('choosing only dossier asks for the scope, with the project first', async (t) => {
  for (const [name, args, first] of [['menu', ['harness'], [ONLY_DOSSIER]], ['--items', ['--items', 'dossier'], []]]) {
    for (const scope of ['project', 'user']) {
      await t.test(`${name}, ${scope}`, async (t) => {
        const { home, base } = setup(t);
        enter(t, base);
        const seen = terminal(t, [...first, scope === 'user' ? ['down', 'return'] : OK, OK, OK]);
        assert.equal(await main(args), 0);
        assert.deepEqual(titles(seen).slice(first.length), ['? Where to install?', '? For which agents?', '? Proceed?']);
        assert.deepEqual(listFiles(home), scope === 'user' ? packageIn('.claude') : []);
        assert.deepEqual(listFiles(base), scope === 'user' ? [] : packageIn('.claude'));
        const [target, ...others] = manifests();
        assert.deepEqual(others, []);
        assert.deepEqual([target.scope, target.base], [scope, scope === 'user' ? home : base]);
        assert.deepEqual(target.entries.map((e) => e.path), ['.claude/skills/dossier', '.claude/skills/dossier-search']);
      });
    }
  }
});

test('cancelling the scope installs nothing', async (t) => {
  const { home, base } = setup(t);
  enter(t, base);
  const seen = terminal(t, [ONLY_DOSSIER, ['escape']]);
  assert.equal(await main(['harness']), 0);
  assert.deepEqual(titles(seen), ['? Harness to install', '? Where to install?']);
  assert.deepEqual([listFiles(home), listFiles(base)], [[], []]);
});

test('harness --user offers only dossier, also from the catalog repo', async (t) => {
  const { home } = setup(t);
  enter(t, REPO);
  const seen = terminal(t, [OK, OK]);
  assert.equal(await main(['harness', '--user']), 0);
  assert.deepEqual(titles(seen), ['? For which agents?', '? Proceed?']);
  assert.doesNotMatch(seen.output, /sdd-lite|task-ledger/);
  assert.deepEqual(listFiles(home), packageIn('.claude'));
});

test('--user without an installer name still goes straight to the skills menu', async (t) => {
  setup(t);
  enter(t, project());
  const seen = terminal(t, []);
  assert.equal(await main(['--user']), 0);
  assert.deepEqual(titles(seen), ['? Skills to install']);
  assert.equal(await main(['--user', '-y']), 1);
});

test('skills still ask for the scope, or need it as a flag', async (t) => {
  const { errors } = setup(t);
  enter(t, project());
  const seen = terminal(t, []);
  assert.equal(await main(['skills']), 0);
  assert.deepEqual(titles(seen), ['? Where to install?']);
  assert.equal(await main(['skills', '--all', '-y']), 1);
  assert.match(errors(), /use --user or --project PATH/);
});

test('the run ends saying how to ask for init', async (t) => {
  for (const scope of ['project', 'user']) {
    await t.test(scope, async (t) => {
      const { base } = setup(t);
      const output = silent(t);
      const target = scope === 'user' ? ['--user'] : ['--project', base];
      assert.equal(await main(['harness', ...target, '--items', 'dossier', '--providers', 'claude', '-y']), 0);
      assert.match(output(), /Next \(dossier\): in each clone, ask your agent to run "dossier init"/);
    });
  }
});

test('a copy in the other scope is warned about and left alone', async (t) => {
  const install = (...args) => main(['harness', ...args, '--items', 'dossier', '--providers', 'claude', '-y']);
  for (const [name, first, second] of [
    ['user, then project', (b) => ['--user'], (b) => ['--project', b]],
    ['project, then user', (b) => ['--project', b], (b) => ['--user']],
  ]) {
    await t.test(name, async (t) => {
      const { home, base, errors } = setup(t);
      silent(t);
      assert.equal(await install(...first(base)), 0);
      assert.doesNotMatch(errors(), /also found/);
      const other = first(base)[0] === '--user' ? home : base;
      const before = snapshot(other);
      // From another folder: the project is known because the installer recorded it.
      assert.equal(await install(...second(base)), 0);
      assert.match(errors(), other === home ? /dossier was also found for your user\./ : /dossier was also found in the project /);
      assert.match(errors(), /\.claude\/skills\/dossier\n.*\.claude\/skills\/dossier-search\n/);
      assert.deepEqual(snapshot(other), before);
      assert.deepEqual([listFiles(home), listFiles(base)], [packageIn('.claude'), packageIn('.claude')]);
    });
  }
});

test('a hand-made copy in the current project is warned about too', async (t) => {
  const { base, errors } = setup(t);
  silent(t);
  enter(t, base);
  writeTree(base, { '.agents/skills/dossier/SKILL.md': 'by hand' });
  assert.equal(await main(['harness', '--user', '--providers', 'claude', '-y']), 0);
  assert.match(errors(), /also found in the project .*\n.*The other copy is in:\n {2}.*\.agents\/skills\/dossier\n/);
});

test('when the project is the home folder there is no other scope to warn about', async (t) => {
  const { home, errors } = setup(t);
  silent(t);
  for (let i = 0; i < 2; i++) assert.equal(await main(['harness', '--project', home, '--items', 'dossier', '--providers', 'claude', '-y']), 0);
  assert.equal(await main(['harness', '--user', '--providers', 'claude', '-y']), 0);
  assert.equal(errors(), '');
});

test('what cannot be read in the other scope does not stop the install', async (t) => {
  const install = (...args) => main(['harness', '--items', 'dossier', '--providers', 'claude', '-y', ...args]);
  const register = (base) => main(['--project', base, '--skills', 'grill-me', '--providers', 'cursor', '-y']);
  await t.test('another project with a file as .claude', async (t) => {
    const { home, base, errors } = setup(t);
    silent(t);
    assert.equal(await register(base), 0);
    writeFileSync(path.join(base, '.claude'), '');
    assert.equal(await install('--user'), 0);
    assert.equal(errors(), '');
    assert.deepEqual(listFiles(home), packageIn('.claude'));
  });
  await t.test('another project without permissions', { skip: process.getuid?.() === 0 || process.platform === 'win32' }, async (t) => {
    const { home, base } = setup(t);
    silent(t);
    assert.equal(await register(base), 0);
    mkdirSync(path.join(base, '.claude'));
    chmodSync(path.join(base, '.claude'), 0);
    const code = await install('--user');
    chmodSync(path.join(base, '.claude'), 0o700);
    assert.equal(code, 0);
    assert.deepEqual(listFiles(home), packageIn('.claude'));
  });
  await t.test('a file as .agents in the home folder', async (t) => {
    const { home, base } = setup(t);
    silent(t);
    writeFileSync(path.join(home, '.agents'), '');
    assert.equal(await install('--project', base), 0);
    assert.deepEqual(listFiles(base), packageIn('.claude'));
  });
});

test('the warning does not ask to delete the other copy when nothing was installed here', async (t) => {
  for (const scope of ['project', 'user']) {
    await t.test(`foreign copy in ${scope}`, async (t) => {
      const { home, base, errors } = setup(t);
      silent(t);
      const flags = { user: ['--user'], project: ['--project', base] };
      const install = (s) => main(['harness', ...flags[s], '--items', 'dossier', '--providers', 'claude', '-y']);
      const other = scope === 'user' ? 'project' : 'user';
      assert.equal(await install(other), 0);
      writeTree(scope === 'user' ? home : base, { '.claude/skills/dossier/SKILL.md': 'mine' });
      assert.equal(await install(scope), 1);
      const [, found] = errors().split('warning: ');
      assert.match(found, /^dossier was also found .*\nIf both are in place, .*this tool removes neither\. The other copy is in:\n/);
      assert.doesNotMatch(errors(), /keep only this one/i);
      // The only folder it asks to delete is the foreign one.
      const [, asked] = errors().split('Delete them or use --force:\n');
      assert.match(asked, /^ {2}.+\/skills\/dossier\n$/);
      assert.equal(asked.includes('  ~/'), scope === 'user');
    });
  }
});

test('the same folder reached by a link is not another copy', async (t) => {
  const { home, base, errors } = setup(t);
  silent(t);
  enter(t, base);
  mkdirSync(path.join(home, '.claude'));
  symlinkSync(path.join(home, '.claude'), path.join(base, '.claude'));
  for (let i = 0; i < 2; i++) assert.equal(await main(['harness', '--user', '--providers', 'claude', '-y']), 0);
  assert.equal(await main(['harness', '--project', base, '--items', 'dossier', '--providers', 'claude', '-y']), 0);
  assert.equal(errors(), '');
});

test('an incomplete dossier is an error; the other harnesses are as before', { skip: process.getuid?.() === 0 || process.platform === 'win32' }, async (t) => {
  for (const [item, blocked, code] of [['dossier', 'dossier-search', 1], ['task-ledger', 'tl-impact', 0]]) {
    await t.test(item, async (t) => {
      const { base, errors } = setup(t);
      const output = silent(t);
      writeTree(base, { [`.claude/skills/${blocked}/SKILL.md`]: 'mine' });
      const dir = path.join(base, '.claude/skills', blocked);
      chmodSync(dir, 0o555);
      const run = () => main(['harness', '--project', base, '--items', item, '--providers', 'claude', '-y', '--force']);
      const result = await run();
      chmodSync(dir, 0o755);
      assert.equal(result, code);
      assert.match(errors(), new RegExp(`could not install ${item} in .*${blocked}`));
      assert.equal(readFileSync(path.join(dir, 'SKILL.md'), 'utf8'), 'mine');
      assert.equal(/dossier \(claude\): incomplete\./.test(errors()), item === 'dossier');
      // Nothing was replaced, so there is no backup to save.
      assert.doesNotMatch(errors(), /Before that/);
      assert.equal(/Next \(/.test(output()), item !== 'dossier');
      assert.equal(await run(), 0);
      assert.doesNotMatch(readFileSync(path.join(dir, 'SKILL.md'), 'utf8'), /^mine$/);
      assert.match(output(), /Next \(/);
    });
  }
});

test('an incomplete dossier says to save the backup before running again', { skip: process.getuid?.() === 0 || process.platform === 'win32' }, async (t) => {
  const { base, errors } = setup(t);
  const output = silent(t);
  writeTree(base, { '.claude/skills/dossier/notes.md': 'mine', '.claude/skills/dossier-search/SKILL.md': 'mine' });
  const dir = path.join(base, '.claude/skills/dossier-search');
  chmodSync(dir, 0o555);
  const code = await main(['harness', '--project', base, '--items', 'dossier,task-ledger', '--providers', 'claude', '-y', '--force']);
  chmodSync(dir, 0o755);
  assert.equal(code, 1);
  const [, backup] = errors().match(/run this again\.\nBefore that, save what you need from (.+): the next run can delete it\n/);
  assert.equal(readFileSync(path.join(backup, '.claude/skills/dossier/notes.md'), 'utf8'), 'mine');
  assert.match(output(), /Next \(task-ledger\)/);
  assert.doesNotMatch(output(), /Next \(dossier\)/);
});

test('a backup that cannot be read is something to save, and does not stop the run', { skip: process.getuid?.() === 0 || process.platform === 'win32' }, async (t) => {
  const { base, errors } = setup(t);
  const output = silent(t);
  const skills = path.join(base, '.claude/skills');
  writeTree(skills, { 'dossier/private/notes.md': 'mine', 'dossier-search/SKILL.md': 'mine' });
  chmodSync(path.join(skills, 'dossier/private'), 0);
  chmodSync(path.join(skills, 'dossier-search'), 0o555);
  const code = await main(['harness', '--project', base, '--all', '--providers', 'claude', '-y', '--force']);
  const targets = path.join(process.env.AI_TOOLS_HOME, 'targets');
  const backup = path.join(targets, readdirSync(targets)[0], 'backup');
  chmodSync(path.join(backup, '.claude/skills/dossier/private'), 0o700);
  chmodSync(path.join(skills, 'dossier-search'), 0o755);
  assert.equal(code, 1);
  assert.ok(errors().includes(`run this again.\nBefore that, save what you need from ${backup}: the next run can delete it\n`));
  assert.doesNotMatch(errors(), /error:/);
  assert.match(output(), /Next: run sddl-init[^]*Next \(task-ledger\)/);
  assert.equal(readFileSync(path.join(backup, '.claude/skills/dossier/private/notes.md'), 'utf8'), 'mine');
});

// What was not installed by this tool: the two skills of an agent go together.
const FOREIGN = {
  dossier: ['dossier'],
  'dossier-search': ['dossier-search'],
  both: ['dossier', 'dossier-search'],
};

test('a dossier folder that this tool did not install is not replaced without --force', async (t) => {
  for (const scope of ['project', 'user']) {
    for (const [name, folders] of Object.entries(FOREIGN)) {
      await t.test(`${scope}, ${name}`, async (t) => {
        const { home, base, errors } = setup(t);
        const output = silent(t);
        const root = scope === 'user' ? home : base;
        const args = ['harness', ...(scope === 'user' ? ['--user'] : ['--project', base]), '--items', 'dossier', '--providers', 'claude', '-y'];
        writeTree(root, Object.fromEntries(folders.map((f) => [`.claude/skills/${f}/SKILL.md`, `my ${f}`])));
        const before = snapshot(root);

        assert.equal(await main(args), 1);
        assert.deepEqual(snapshot(root), before);
        assert.match(output(), /unmanaged: claude/);
        assert.doesNotMatch(output(), /update: |Next \(dossier\)/);
        assert.match(errors(), /skipped \(unmanaged\): dossier \(claude\) {2}\(--force to overwrite\)/);
        assert.match(errors(), /installed together, .* Delete them or use --force:/);
        for (const f of FOREIGN.both) assert.equal(errors().includes(`/skills/${f}\n`), folders.includes(f), f);
        assert.deepEqual(manifests(), []);
        const from = output().length;
        assert.equal(await main(['harness', '--status', '--project', base]), 0);
        assert.match(output().slice(from), /^ {2}dossier +unmanaged: claude$/m);

        assert.equal(await main([...args, '--force']), 0);
        assert.deepEqual(listFiles(root), packageIn('.claude'));
        assert.ok(sameDir(SKILLS, path.join(root, '.claude/skills')));
        const [target] = manifests();
        assert.equal(target.entries.length, 2);
        const kept = dataFiles().filter((f) => f.includes('/backup/'));
        assert.deepEqual(kept.map((f) => f.split('/backup/')[1]), folders.map((f) => `.claude/skills/${f}/SKILL.md`).sort());
      });
    }
  }
});

test('in a menu, a foreign dossier folder is marked, and replacing it has to be chosen', async (t) => {
  for (const [name, keys, replaced, flags] of [['skip', OK, false, []], ['overwrite', ['down', 'return'], true, []], ['--force', OK, true, ['--force']]]) {
    await t.test(name, async (t) => {
      const { base } = setup(t);
      enter(t, base);
      writeTree(base, { '.claude/skills/dossier/SKILL.md': 'mine' });
      const seen = terminal(t, [ONLY_DOSSIER, OK, OK, keys]);
      assert.equal(await main(['harness', ...flags]), replaced ? 0 : 1);
      assert.match(seen.menus[0], /dossier +~ /);
      assert.equal(/Yes, skip unmanaged[^]*Overwrite \(backup kept\)/.test(seen.menus[3]), !flags.length);
      assert.deepEqual(listFiles(base), replaced ? packageIn('.claude') : ['.claude/skills/dossier/SKILL.md']);
    });
  }
});

test('a foreign copy for one agent does not stop the other', async (t) => {
  const { base, errors } = setup(t);
  silent(t);
  writeTree(base, { '.agents/skills/dossier/SKILL.md': 'mine' });
  assert.equal(await main(['harness', '--project', base, '--items', 'dossier', '--providers', 'claude,agents', '-y']), 0);
  assert.deepEqual(listFiles(base), ['.agents/skills/dossier/SKILL.md', ...packageIn('.claude')]);
  assert.match(errors(), /skipped \(unmanaged\): dossier \(agents\) /);
});

test('a link is foreign, and an identical copy is registered', async (t) => {
  const { home, base } = setup(t);
  const output = silent(t);
  mkdirSync(path.join(home, '.claude/skills'), { recursive: true });
  symlinkSync(path.join(SKILLS, 'dossier'), path.join(home, '.claude/skills/dossier'));
  assert.equal(await main(['harness', '--user', '--providers', 'claude', '-y']), 1);
  assert.ok(lstatSync(path.join(home, '.claude/skills/dossier')).isSymbolicLink());

  cpSync(SKILLS, path.join(base, '.claude/skills'), { recursive: true });
  const from = output().length;
  assert.equal(await main(['harness', '--project', base, '--items', 'dossier', '--providers', 'claude', '-y']), 0);
  assert.match(output().slice(from), /Everything up to date\.\nNext \(dossier\): .*"dossier init"/);
  assert.equal(manifests().find((m) => m.scope === 'project').entries.length, 2);
});

test('the other harnesses still replace what they find, and skills still skip it', async (t) => {
  const { base, errors } = setup(t);
  const output = silent(t);
  const run = (...args) => main([...args, '--project', base, '--providers', 'claude', '-y']);
  writeTree(base, {
    'sdd-lite/README.md': 'x', '.claude/skills/sddl-init/SKILL.md': 'x', '.claude/skills/tl-task/SKILL.md': 'x', '.claude/skills/grill-me/SKILL.md': 'x',
  });
  assert.equal(await run('harness', '--items', 'sdd-lite,task-ledger'), 0);
  assert.match(output(), /update: claude · new: claude/);
  assert.doesNotMatch(output(), /unmanaged/);
  assert.equal(errors(), '');
  for (const f of ['sdd-lite/README.md', '.claude/skills/sddl-init/SKILL.md', '.claude/skills/tl-task/SKILL.md']) {
    assert.notEqual(readFileSync(path.join(base, f), 'utf8'), 'x', f);
  }
  assert.equal(await run('--skills', 'grill-me'), 1);
  assert.equal(readFileSync(path.join(base, '.claude/skills/grill-me/SKILL.md'), 'utf8'), 'x');
  assert.equal(errors(), 'warning: skipped (unmanaged): grill-me (claude)  (--force to overwrite)\n');
});

test('the closing lines suit what was installed', async (t) => {
  const { base } = setup(t);
  const output = silent(t);
  const tail = async (items) => {
    const from = output().length;
    assert.equal(await main(['harness', '--project', base, '--items', items, '--providers', 'claude', '-y']), 0);
    return output().slice(from);
  };
  const dossier = await tail('dossier');
  assert.match(dossier, /See --status\n$/);
  assert.doesNotMatch(dossier, /--uninstall/);
  assert.match(await tail('sdd-lite'), /See --status · remove with --uninstall\n$/);
  assert.doesNotMatch(await tail('sdd-lite'), /Next/);
  const mixed = await tail('dossier,task-ledger');
  assert.match(mixed, /Next \(task-ledger\): .*\nNext \(dossier\): .*\nSee --status · remove with --uninstall\n$/);
});

test('from the catalog repo, the error for dossier mentions --user', async (t) => {
  const { errors } = setup(t);
  silent(t);
  enter(t, REPO);
  assert.equal(await main(['--items', 'dossier', '-y']), 1);
  assert.match(errors(), /\(use --project PATH or --user\)/);
  assert.equal(await main(['--items', 'task-ledger', '-y']), 1);
  assert.match(errors(), /\(use --project PATH\)\n$/);
});

test('--list --user leaves out the harnesses that are project-only', async (t) => {
  const { home } = setup(t);
  const output = silent(t);
  for (const args of [['--list', '--user'], ['harness', '--list', '--user']]) {
    const from = output().length;
    assert.equal(await main(args), 0);
    assert.match(output().slice(from), /^ {2}dossier /m);
    assert.doesNotMatch(output().slice(from), /sdd-lite|task-ledger/);
  }
  const from = output().length;
  assert.equal(await main(['harness', '--list']), 0);
  assert.match(output().slice(from), /sdd-lite[^]*task-ledger[^]*dossier/);
  rmSync(home, { recursive: true });
  assert.equal(await main(['--list', '--user']), 0);
});

test('--status from the catalog repo shows a user install', async (t) => {
  setup(t);
  const output = silent(t);
  enter(t, REPO);
  assert.equal(await main(['harness', '--user', '--providers', 'claude', '-y']), 0);
  const from = output().length;
  assert.equal(await main(['--status']), 0);
  assert.match(output().slice(from), /^User {2}~ · harness\n {2}dossier .*up to date: claude/m);
  assert.equal(output().slice(from).match(/^Project /gm).length, 1);
});

test('harness --status does not depend on the home folder', async (t) => {
  const { home, base, errors } = setup(t);
  const output = silent(t);
  writeFileSync(path.join(home, '.agents'), '');
  assert.equal(await main(['harness', '--status', '--project', base]), 0);
  assert.match(errors(), /could not check dossier in ~: ENOTDIR/);
  assert.doesNotMatch(output().split(/^User /m)[1], /nothing installed/);
  rmSync(home, { recursive: true });
  const from = output().length;
  assert.equal(await main(['harness', '--status', '--project', base]), 0);
  assert.doesNotMatch(output().slice(from), /^User/m);
});

test('the other harnesses and a single scope give no warning', async (t) => {
  const { home, base, errors } = setup(t);
  silent(t);
  writeTree(home, { '.claude/skills/tl-task/SKILL.md': 'x', '.claude/skills/sddl-init/SKILL.md': 'x' });
  assert.equal(await main(['harness', '--project', base, '--all', '--providers', 'claude', '-y']), 0);
  assert.equal(await main(['harness', '--project', base, '--all', '--providers', 'claude', '-y']), 0);
  assert.equal(errors(), '');
});

test('a project install does not need the home folder', async (t) => {
  const { home, base } = setup(t);
  silent(t);
  rmSync(home, { recursive: true });
  assert.equal(await main(['harness', '--project', base, '--items', 'dossier', '--providers', 'claude', '-y']), 0);
  assert.deepEqual(listFiles(base), packageIn('.claude'));
});

test('--status reports dossier in both scopes and the others only in the project', async (t) => {
  const { home, base } = setup(t);
  const output = silent(t);
  await main(['harness', '--project', base, '--items', 'sdd-lite', '--providers', 'claude', '-y']);
  await main(['harness', '--user', '--providers', 'claude', '-y']);
  writeTree(home, { 'sdd-lite/README.md': 'not ours' });
  const from = output().length;
  assert.equal(await main(['harness', '--status', '--project', base]), 0);
  const [inProject, inUser] = output().slice(from).split(/^User /m);
  assert.match(inProject, /sdd-lite .*up to date/);
  assert.doesNotMatch(inProject, /dossier/);
  assert.match(inUser, /dossier .*up to date: claude/);
  assert.doesNotMatch(inUser, /sdd-lite/);
});

test('with --user the harness installer is listed, and it still cannot uninstall', async (t) => {
  const { errors } = setup(t);
  assert.deepEqual(offeredInstallers(parseCli(['--user']), REPO).map((i) => i.id), ['skills', 'harness']);
  assert.equal(await main(['harness', '--uninstall', '--user', '-y']), 1);
  assert.match(errors(), /harness cannot be uninstalled/);
});

// The earlier version is a copy of the catalog with other skill files, installed by its own installer.
function earlierCatalog() {
  const root = path.join(tempDir(), 'ai-tools');
  for (const dir of ['scripts/installer', 'harness/stable']) {
    cpSync(path.join(REPO, dir), path.join(root, dir), { recursive: true, filter: (src) => path.basename(src) !== 'node_modules' });
  }
  const skills = path.join(root, 'harness/stable/dossier/skills');
  writeTree(skills, {
    'dossier/SKILL.md': 'earlier', 'dossier/scripts/status.mjs': '// earlier', 'dossier/references/retired.md': 'gone in this version',
    'dossier-search/SKILL.md': 'earlier search',
  });
  rmSync(path.join(skills, 'dossier/references/outputs.md'));
  return { cli: path.join(root, 'scripts/installer/cli.js'), skills };
}

test('updating from an earlier version changes the skills, not the data or the configuration', async (t) => {
  const earlier = earlierCatalog();
  for (const scope of ['project', 'user']) {
    await t.test(scope, async (t) => {
      const { home, base } = setup(t);
      const output = silent(t);
      const args = ['harness', ...(scope === 'user' ? ['--user'] : ['--project', base]), '--items', 'dossier', '--providers', 'claude', '-y'];
      const run = spawnSync(process.execPath, [earlier.cli, ...args], { cwd: base, encoding: 'utf8' });
      assert.equal(run.status, 0, run.stderr);
      const dest = path.join(scope === 'user' ? home : base, '.claude/skills');
      assert.ok(sameDir(earlier.skills, dest));

      const data = writeTree(path.join(home, 'Workspaces/app/workspace'), {
        'workspace.yaml': 'version: 1\n', 'PROJECT.md': '# App\n', 'analyses/APP-1-slow/README.md': 'status: active\n',
      });
      writeTree(home, { '.config/dossier/config.yaml': 'version: 1\n' });
      writeTree(base, { '.local/workspace/checkout.yaml': 'version: 1\n', 'CLAUDE.local.md': 'block\n', '.git/info/exclude': '.local/\n' });
      symlinkSync(data, path.join(base, '.local/workspace/data'));
      const own = () => [...snapshot(home), ...snapshot(base)].filter(([f]) => !f.startsWith('.claude/skills/'));
      const before = own();
      assert.equal(before.length, 8);

      assert.equal(await main(args), 0);
      assert.match(output(), /update: claude/);
      assert.ok(sameDir(SKILLS, dest));
      assert.ok(!existsSync(path.join(dest, 'dossier/references/retired.md')));
      assert.deepEqual(own(), before);
    });
  }
});
