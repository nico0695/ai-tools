// Run with: node --test tests/dossier/scripts/*.test.mjs
// Every test works in its own temporary folder, with HOME, DOSSIER_HOME and TMPDIR inside it.

import assert from 'node:assert/strict';
import { execFileSync, spawnSync } from 'node:child_process';
import {
  chmodSync, lstatSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, readlinkSync, realpathSync, renameSync,
  rmSync, symlinkSync, writeFileSync,
} from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';

const SCRIPT = fileURLToPath(new URL('../../../harness/stable/dossier/skills/dossier/scripts/status.mjs', import.meta.url));
const REMOTE = 'git@github.com:Company/shop-web.git';
const REPOSITORY = 'github.com/company/shop-web';
const asRoot = process.getuid?.() === 0 && 'permissions do not apply to root';

function sandbox(t) {
  const root = realpathSync.native(mkdtempSync(path.join(os.tmpdir(), 'dossier status ñ-')));
  t.after(() => {
    execFileSync('chmod', ['-R', 'u+rwX', root]);
    rmSync(root, { recursive: true, force: true });
  });
  const at = (...parts) => path.join(root, ...parts);
  // Inherited Git variables, as in a hook, would make these commands write in another repository.
  const inherited = Object.entries(process.env).filter(([name]) => !name.startsWith('GIT_'));
  const env = {
    ...Object.fromEntries(inherited), HOME: at('home'), DOSSIER_HOME: at('dossier-home'),
    TMPDIR: at('tmp'), TMP: at('tmp'), TEMP: at('tmp'),
    GIT_CONFIG_GLOBAL: at('gitconfig'), GIT_CONFIG_NOSYSTEM: '1',
  };
  mkdirSync(at('home'));
  mkdirSync(at('tmp'));

  const box = {
    root, at, env,
    write(file, content) {
      mkdirSync(path.dirname(at(file)), { recursive: true });
      writeFileSync(at(file), content);
      return at(file);
    },
    link(target, file) {
      mkdirSync(path.dirname(at(file)), { recursive: true });
      symlinkSync(target, at(file));
    },
    git: (cwd, ...args) => execFileSync('git', args, { cwd: at(cwd), env, encoding: 'utf8', stdio: 'pipe' }),
    repo(name, remote = REMOTE) {
      mkdirSync(at(name), { recursive: true });
      box.git(name, 'init', '-q');
      if (remote) box.git(name, 'remote', 'add', 'origin', remote);
      box.git(name, '-c', 'user.name=t', '-c', 'user.email=t@example.invalid', 'commit', '-q', '--allow-empty', '-m', 'init');
      box.write(`${name}/.git/info/exclude`, '/.local/workspace\n');
      return at(name);
    },
    data(folder = 'work/shop/workspace', { id = 'shop', repository = REPOSITORY } = {}) {
      box.write(`${folder}/workspace.yaml`,
        `version: 1\nproject:\n  id: ${id}\n  name: Shop Web\n${repository ? `  repository: ${repository}\n` : ''}`);
      return at(folder);
    },
    connect(clone, data = at('work/shop/workspace'), { id = 'shop', link = true } = {}) {
      box.write(`${clone}/.local/workspace/checkout.yaml`, `version: 1\nproject: ${id}\nmode: shared\ndata: ${data}\n`);
      if (link) box.link(data, `${clone}/.local/workspace/data`);
    },
    run(cwd, args = [], extra = {}) {
      return spawnSync(process.execPath, [SCRIPT, ...args], { cwd: at(cwd), env: { ...env, ...extra }, encoding: 'utf8' });
    },
    status(cwd, ...args) {
      const result = box.run(cwd, args);
      assert.equal(result.status, 0, result.stderr);
      return JSON.parse(result.stdout);
    },
  };
  return box;
}

const codes = (status) => status.problems.map((p) => `${p.level}:${p.code}`);

// Every entry with its type, times and content, to prove that nothing was written.
function snapshot(folder, prefix = '') {
  return readdirSync(folder).sort().flatMap((name) => {
    const file = path.join(folder, name);
    const info = lstatSync(file);
    const entry = `${prefix}${name} ${info.mode} ${info.mtimeMs} ${info.ctimeMs}`;
    if (info.isSymbolicLink()) return [`${entry} -> ${readlinkSync(file)}`];
    if (info.isDirectory()) return [entry, ...snapshot(file, `${prefix}${name}/`)];
    return [`${entry} ${readFileSync(file, 'base64')}`];
  });
}

test('a connected clone is ready and reports the whole contract', (t) => {
  const box = sandbox(t);
  box.repo('repos/shop');
  box.data();
  box.connect('repos/shop');
  const config = box.write('dossier-home/config.yaml', `version: 1\nbase: ${box.at('work')}\n`);
  mkdirSync(box.at('repos/shop/src/deep'), { recursive: true });
  assert.deepEqual(box.status('repos/shop/src/deep', '--known'), {
    version: 1,
    state: 'ready',
    project: { id: 'shop', name: 'Shop Web', repository: REPOSITORY },
    checkout: { current: box.at('repos/shop'), main: box.at('repos/shop'), worktree: false },
    data: { mode: 'shared', path: box.at('work/shop/workspace'), readable: true, writable: true, link: 'ok' },
    config,
    problems: [],
    known: [{ id: 'shop', repository: REPOSITORY, path: box.at('work/shop/workspace') }],
  });
  assert.equal('known' in box.status('repos/shop'), false);
});

test('two clones and a worktree report the same data', (t) => {
  const box = sandbox(t);
  box.repo('repos/shop');
  box.repo('repos/shop two', 'https://user:secret@github.com/company/shop-web');
  box.git('repos/shop', 'worktree', 'add', '-q', box.at('repos/shop-hotfix'));
  const data = box.data();
  box.connect('repos/shop');
  box.connect('repos/shop two');
  const reports = ['repos/shop', 'repos/shop two', 'repos/shop-hotfix'].map((c) => box.status(c));
  assert.deepEqual(reports.map((r) => r.data.path), [data, data, data]);
  assert.deepEqual(reports.map((r) => r.state), ['ready', 'ready', 'ready']);
  assert.deepEqual(reports[2].checkout, { current: box.at('repos/shop-hotfix'), main: box.at('repos/shop'), worktree: true });
});

test('a worktree looks at the link of the main checkout', (t) => {
  const box = sandbox(t);
  box.repo('shop');
  box.git('shop', 'worktree', 'add', '-q', box.at('hotfix'));
  box.data();
  box.connect('shop', undefined, { link: false });
  const status = box.status('hotfix');
  assert.equal(status.data.link, 'missing');
  assert.equal(status.problems[0].path, box.at('shop/.local/workspace/data'));
});

test('a worktree with its own configuration does not inherit', (t) => {
  const box = sandbox(t);
  box.repo('shop');
  box.git('shop', 'worktree', 'add', '-q', box.at('hotfix'));
  box.data();
  box.connect('shop');
  const other = box.data('elsewhere/workspace');
  box.connect('hotfix', other);
  assert.equal(box.status('hotfix').data.path, other);
  assert.equal(box.status('shop').data.path, box.at('work/shop/workspace'));

  box.write('hotfix/.local/workspace/checkout.yaml', 'nonsense');
  assert.deepEqual(codes(box.status('hotfix')), ['blocking:config-invalid']);
});

test('a worktree of a bare repository stands on its own', (t) => {
  const box = sandbox(t);
  box.repo('origin-clone');
  box.git('.', 'clone', '-q', '--bare', box.at('origin-clone'), box.at('bare/.git'));
  box.git('bare/.git', 'worktree', 'add', '-q', box.at('bare/main-tree'));
  const status = box.status('bare/main-tree');
  assert.equal(status.state, 'not-initialized');
  assert.deepEqual(status.checkout, { current: box.at('bare/main-tree'), main: box.at('bare/main-tree'), worktree: true });
});

test('a submodule is its own project', (t) => {
  const box = sandbox(t);
  box.repo('plugin');
  box.repo('shop');
  box.git('shop', '-c', 'protocol.file.allow=always', 'submodule', '--quiet', 'add', box.at('plugin'), 'plugin');
  assert.deepEqual(box.status('shop/plugin').checkout,
    { current: box.at('shop/plugin'), main: box.at('shop/plugin'), worktree: false });
  box.git('shop/plugin', 'worktree', 'add', '-q', box.at('plugin-hotfix'));
  assert.deepEqual(box.status('plugin-hotfix').checkout,
    { current: box.at('plugin-hotfix'), main: box.at('shop/plugin'), worktree: true });

  // The worktree survives the folder of the submodule.
  renameSync(box.at('shop/plugin'), box.at('moved'));
  assert.deepEqual(box.status('plugin-hotfix').checkout,
    { current: box.at('plugin-hotfix'), main: box.at('plugin-hotfix'), worktree: true });
});

test('a worktree of a separate Git folder does not take that folder for a checkout', (t) => {
  const box = sandbox(t);
  mkdirSync(box.at('sep'));
  box.git('.', 'init', '-q', `--separate-git-dir=${box.at('sep/.git')}`, box.at('work'));
  box.write('work/a.txt', 'x');
  box.git('work', 'add', 'a.txt');
  box.git('work', '-c', 'user.name=t', '-c', 'user.email=t@example.invalid', 'commit', '-q', '-m', 'init');
  box.git('work', 'worktree', 'add', '-q', box.at('hotfix'));
  assert.deepEqual(box.status('hotfix').checkout, { current: box.at('hotfix'), main: box.at('hotfix'), worktree: true });
  assert.deepEqual(box.status('work').checkout, { current: box.at('work'), main: box.at('work'), worktree: false });
});

test('a worktree inherits from a main checkout that has no files on disk', async (t) => {
  const arrange = {
    'cloned with --no-checkout': (box) => box.git('.', 'clone', '-q', '--no-checkout', box.at('source'), box.at('hub')),
    'sparse checkout without files': (box) => {
      box.git('.', 'clone', '-q', box.at('source'), box.at('hub'));
      box.git('hub', 'sparse-checkout', 'set', '--no-cone', '/nothing/');
    },
    'files deleted by hand': (box) => {
      box.git('.', 'clone', '-q', box.at('source'), box.at('hub'));
      rmSync(box.at('hub/a.txt'));
    },
  };
  for (const [name, prepare] of Object.entries(arrange)) {
    await t.test(name, (t) => {
      const box = sandbox(t);
      box.repo('source');
      box.write('source/a.txt', 'x');
      box.git('source', 'add', 'a.txt');
      box.git('source', '-c', 'user.name=t', '-c', 'user.email=t@example.invalid', 'commit', '-q', '-m', 'file');
      prepare(box);
      assert.deepEqual(readdirSync(box.at('hub')), ['.git']);
      box.git('hub', 'worktree', 'add', '-q', '-b', 'fix', box.at('hotfix'));
      if (name !== 'files deleted by hand') assert.equal(box.status('hotfix').checkout.main, box.at('hub'));
      box.write('hub/.git/info/exclude', '/.local/workspace\n');
      const data = box.data();
      box.connect('hub');
      const status = box.status('hotfix');
      assert.deepEqual([status.state, status.checkout.main, status.data?.path], ['ready', box.at('hub'), data]);
    });
  }
});

test('a clone left out when the data moves still works through the link of the other clone', (t) => {
  const box = sandbox(t);
  box.repo('a');
  box.repo('b');
  const old = box.data('a/.local/workspace/data');
  box.connect('b', old);
  mkdirSync(box.at('work/shop'), { recursive: true });
  renameSync(old, box.at('work/shop/workspace'));
  symlinkSync(box.at('work/shop/workspace'), old);
  const status = box.status('b');
  assert.deepEqual([status.state, status.data.path], ['ready', box.at('work/shop/workspace')]);
  rmSync(old);
  assert.deepEqual(codes(box.status('b')), ['blocking:data-missing']);
});

test('a repository that Git cannot open is reported with the reason', (t) => {
  const box = sandbox(t);
  box.repo('shop');
  box.git('shop', 'config', 'core.repositoryformatversion', '99');
  const status = box.status('shop');
  assert.deepEqual(codes(status), ['blocking:no-git']);
  assert.match(status.problems[0].message, /^Git could not open this repository: .*99/);
});

test('without Git it is blocked and nothing else is reported', (t) => {
  const box = sandbox(t);
  mkdirSync(box.at('plain'));
  const status = box.status('plain');
  assert.equal(status.state, 'blocked');
  assert.deepEqual([status.project, status.checkout, status.data, status.config], [null, null, null, null]);
  assert.deepEqual(codes(status), ['blocking:no-git']);
  assert.equal(status.problems[0].path, box.at('plain'));
});

test('a clone that is not connected only reports its repository', (t) => {
  const box = sandbox(t);
  box.repo('shop');
  const status = box.status('shop');
  assert.equal(status.state, 'not-initialized');
  assert.deepEqual(status.project, { repository: REPOSITORY });
  assert.equal(status.data, null);
  assert.deepEqual(status.problems, []);
});

test('without config.yaml the base is ~/Workspaces', (t) => {
  const box = sandbox(t);
  box.repo('shop');
  const data = box.data('home/Workspaces/shop/workspace');
  const status = box.status('shop', '--known');
  assert.equal(status.config, null);
  assert.deepEqual(status.known, [{ id: 'shop', repository: REPOSITORY, path: data }]);
});

test('without DOSSIER_HOME the preferences are read from ~/.config/dossier', (t) => {
  const box = sandbox(t);
  box.repo('shop');
  const file = box.write('home/.config/dossier/config.yaml', 'version: 1\nbase: ~/dev/data\n');
  const data = box.data('home/dev/data/shop/workspace');
  const status = JSON.parse(box.run('shop', ['--known'], { DOSSIER_HOME: '' }).stdout);
  assert.equal(status.config, file);
  assert.deepEqual(status.known.map((k) => k.path), [data]);
});

test('paths in checkout.yaml accept ~, quotes and comments', (t) => {
  const box = sandbox(t);
  box.repo('shop');
  const data = box.data('home/My #1 data/workspace');
  box.write('shop/.local/workspace/checkout.yaml',
    '# this clone\nversion: 1\nproject: shop   # id\nmode: shared\ndata: "~/My #1 data/workspace"\nintegrations:\n  task-ledger: ~/ledger\n');
  const status = box.status('shop');
  assert.equal(status.data.path, data);
  assert.equal(status.state, 'partial');
});

test('configuration files accept BOM, CRLF and single quotes', (t) => {
  const box = sandbox(t);
  box.repo('shop');
  const data = box.data("home/Nico's #1 data/workspace");
  box.write('shop/.local/workspace/checkout.yaml',
    "\uFEFFversion: 1\r\nproject: shop\r\nmode: shared\r\ndata: '~/Nico''s #1 data/workspace' # it''s mine\r\n");
  const status = box.status('shop');
  assert.deepEqual(codes(status), ['optional:link-missing']);
  assert.equal(status.data.path, data);
});

test('links are resolved before reporting and comparing', (t) => {
  const box = sandbox(t);
  box.repo('real-shop');
  box.link(box.at('real-shop'), 'shop');
  const data = box.data('disk/shop/workspace');
  box.link(box.at('disk'), 'work');
  box.connect('real-shop', box.at('work/shop/workspace'));
  const status = box.status('shop');
  assert.equal(status.checkout.current, box.at('real-shop'));
  assert.equal(status.data.path, data);
  assert.equal(status.data.link, 'ok');
  assert.equal(status.state, 'ready');
});

test('local mode uses the folder in the clone and has no link', (t) => {
  const box = sandbox(t);
  box.repo('shop');
  const data = box.data('shop/.local/workspace/data');
  box.write('shop/.local/workspace/checkout.yaml', 'version: 1\nproject: shop\nmode: local\n');
  const status = box.status('shop');
  assert.equal(status.state, 'ready');
  assert.deepEqual(status.data, { mode: 'local', path: data, readable: true, writable: true, link: 'none' });

  renameSync(data, box.at('moved'));
  assert.deepEqual(codes(box.status('shop')), ['blocking:data-missing']);
  symlinkSync(box.at('moved'), data);
  assert.deepEqual(codes(box.status('shop')), ['blocking:data-missing']);
});

test('link problems are optional and the configured data is used', async (t) => {
  const cases = {
    missing: () => {},
    broken: (box) => box.link(box.at('gone'), 'shop/.local/workspace/data'),
    wrong: (box) => box.link(box.data('other/workspace', { id: 'other' }), 'shop/.local/workspace/data'),
  };
  for (const [link, arrange] of Object.entries(cases)) {
    await t.test(link, (t) => {
      const box = sandbox(t);
      box.repo('shop');
      const data = box.data();
      box.connect('shop', data, { link: false });
      arrange(box);
      const status = box.status('shop');
      assert.equal(status.state, 'partial');
      assert.equal(status.data.link, link);
      assert.equal(status.data.path, data);
      assert.deepEqual(codes(status), [`optional:link-${link}`]);
      assert.equal(status.problems[0].path, box.at('shop/.local/workspace/data'));
    });
  }
});

test('a folder where the link goes is wrong with content and missing when empty', (t) => {
  const box = sandbox(t);
  box.repo('shop');
  box.data();
  box.connect('shop', undefined, { link: false });
  mkdirSync(box.at('shop/.local/workspace/data'));
  assert.deepEqual(codes(box.status('shop')), ['optional:link-missing']);
  box.write('shop/.local/workspace/data/note.md', 'mine');
  assert.deepEqual(codes(box.status('shop')), ['optional:link-wrong']);
});

test('missing data blocks and reports only the cause', (t) => {
  const box = sandbox(t);
  box.repo('shop');
  box.connect('shop');
  const status = box.status('shop');
  assert.equal(status.state, 'blocked');
  assert.deepEqual(codes(status), ['blocking:data-missing']);
  assert.deepEqual(status.data,
    { mode: 'shared', path: box.at('work/shop/workspace'), readable: false, writable: false, link: 'broken' });
  assert.deepEqual(status.project, { id: 'shop', repository: REPOSITORY });

  box.write('work/shop/workspace', 'a file');
  assert.deepEqual(codes(box.status('shop')), ['blocking:data-missing']);
});

test('data of another project, or without identity, blocks', (t) => {
  const box = sandbox(t);
  box.repo('shop');
  const data = box.data(undefined, { id: 'payments' });
  box.connect('shop');
  const status = box.status('shop');
  assert.equal(status.state, 'blocked');
  assert.deepEqual(codes(status), ['blocking:identity-mismatch']);
  assert.match(status.problems[0].message, /"shop".*"payments"/);
  assert.equal(status.problems[0].path, path.join(data, 'workspace.yaml'));

  rmSync(path.join(data, 'workspace.yaml'));
  assert.deepEqual(codes(box.status('shop')), ['blocking:identity-mismatch']);
});

test('missing permissions block', { skip: asRoot }, (t) => {
  const box = sandbox(t);
  box.repo('shop');
  const data = box.data();
  box.connect('shop');
  chmodSync(data, 0o500);
  let status = box.status('shop');
  assert.deepEqual(codes(status), ['blocking:not-writable']);
  assert.deepEqual([status.state, status.data.readable, status.data.writable], ['blocked', true, false]);

  chmodSync(data, 0o000);
  status = box.status('shop');
  assert.deepEqual(codes(status), ['blocking:not-readable']);
  assert.equal(status.data.readable, false);

  chmodSync(data, 0o700);
  chmodSync(box.at('work'), 0o000);
  assert.deepEqual(codes(box.status('shop')), ['blocking:not-readable']);
  chmodSync(box.at('work'), 0o700);
  chmodSync(box.at('shop/.local/workspace/checkout.yaml'), 0o000);
  status = box.status('shop');
  assert.deepEqual(codes(status), ['blocking:not-readable']);
  assert.equal(status.data, null);
});

test('an unrecognized checkout.yaml blocks', async (t) => {
  const good = 'version: 1\nproject: shop\nmode: shared\ndata: /x\n';
  const cases = {
    'unknown field': `${good}color: red\n`,
    'unknown version': good.replace('1', '2'),
    'quoted version': good.replace('1', '"1"'),
    'missing project': good.replace('project: shop\n', ''),
    'project not in kebab-case': good.replace('shop', 'Shop Web'),
    'unknown mode': good.replace('shared', 'remote'),
    'shared without data': good.replace('data: /x\n', ''),
    'local with data': good.replace('shared', 'local'),
    'home as null': good.replace('/x', '~'),
    'relative path': good.replace('/x', 'x/y'),
    'variable in a path': good.replace('/x', '$HOME/x'),
    'unknown integration': `${good}integrations:\n  jira: /x\n`,
    'section without a section': `${good}integrations: /x\n`,
    'repeated field': `${good}mode: local\n`,
    'two levels of nesting': `${good}integrations:\n  task-ledger:\n    path: /x\n`,
    'uneven indentation': `${good}integrations:\n  task-ledger: /x\n    sdd-lite: /x\n`,
    'block text': good.replace('/x', '|\n  /x'),
    anchor: good.replace('/x', '&a /x'),
    'inline map': `${good}integrations: {task-ledger: /x}\n`,
    'list instead of text': good.replace('shop', '[shop]'),
    tabs: `${good}integrations:\n\ttask-ledger: /x\n`,
    'unclosed quotes': good.replace('/x', '"/x'),
    'free text': 'hello\n',
    'empty file': '',
  };
  const box = sandbox(t);
  box.repo('shop');
  for (const [name, content] of Object.entries(cases)) {
    await t.test(name, () => {
      const file = box.write('shop/.local/workspace/checkout.yaml', content);
      const status = box.status('shop');
      assert.equal(status.state, 'blocked');
      assert.deepEqual(codes(status), ['blocking:config-invalid']);
      assert.equal(status.problems[0].path, file);
      assert.equal(status.data, null);
      assert.equal(readFileSync(file, 'utf8'), content);
    });
  }
});

test('an unrecognized workspace.yaml or config.yaml blocks', (t) => {
  const box = sandbox(t);
  box.repo('shop');
  const data = box.data();
  box.connect('shop');
  const identity = path.join(data, 'workspace.yaml');
  const good = readFileSync(identity, 'utf8');
  for (const extra of ['owner: me\n', 'integrations:\n  task-ledger: sometimes\n', 'preferences:\n  analysis_date_prefix: yes\n']) {
    writeFileSync(identity, good + extra);
    const status = box.status('shop');
    assert.deepEqual(codes(status), ['blocking:config-invalid']);
    assert.equal(status.problems[0].path, identity);
  }
  writeFileSync(identity, `${good}preferences:\n  analysis_date_prefix: true\nintegrations:\n  task-ledger: shared\n  sdd-lite: by-clone\n`);
  assert.equal(box.status('shop').state, 'ready');

  const config = box.write('dossier-home/config.yaml', 'version: 1\nbase: relative/path\n');
  const status = box.status('shop', '--known');
  assert.deepEqual(codes(status), ['blocking:config-invalid']);
  assert.equal(status.config, config);
  assert.equal(status.problems[0].path, config);
  assert.deepEqual(status.known, []);
  assert.equal(status.data.path, data);
});

test('remotes are normalized to server and path', async (t) => {
  const cases = [
    ['git@github.com:Company/shop-web.git', REPOSITORY],
    ['https://github.com/company/shop-web', REPOSITORY],
    ['https://user:p%40ss@github.com/Company/Shop-Web.git/', REPOSITORY],
    ['ssh://git@github.com:22/company/shop-web.git', REPOSITORY],
    ['https://github.com:443/company/shop-web.git', REPOSITORY],
    ['git://github.com/company/shop-web.git', REPOSITORY],
    ['github.com:company/shop-web.git', REPOSITORY],
    ['https://gitlab.example.com/group/sub/shop.git', 'gitlab.example.com/group/sub/shop'],
    ['ssh://git@git.example.com:7999/team/shop.git', 'git.example.com:7999/team/shop'],
    ['/srv/git/shop.git', null],
    ['file:///srv/git/shop.git', null],
    ['../shop.git', null],
    ['file://localhost/srv/git/shop.git', null],
    ['git@[::1]:c/s.git', '[::1]/c/s'],
    ['ssh://git@[::1]:22/c/s.git', '[::1]/c/s'],
    ['https://user:p%40ss/x@github.com/company/shop-web.git', null],
    ['https://user:123/p%40ss@github.com/company/shop-web.git', null],
    ['https://user:p%40ss@x/y@github.com/company/shop-web.git', null],
    ['user:p%40ss/x@github.com/company/shop-web.git', null],
    ['https://user:123/p%40ss#x@github.com/company/shop-web.git', null],
    ['https://user:p%40ss/company/shop-web.git', null],
  ];
  const box = sandbox(t);
  box.repo('shop');
  for (const [url, expected] of cases) {
    await t.test(url, () => {
      box.git('shop', 'remote', 'set-url', 'origin', url);
      const result = box.run('shop');
      assert.equal(JSON.parse(result.stdout).project.repository, expected);
      assert.doesNotMatch(result.stdout, /p%40ss|user:/);
    });
  }
});

test('the remote is origin or the only one, and never a guess', (t) => {
  const box = sandbox(t);
  box.repo('shop', null);
  assert.equal(box.status('shop').project.repository, null);
  box.git('shop', 'remote', 'add', 'upstream', REMOTE);
  assert.equal(box.status('shop').project.repository, REPOSITORY);
  box.git('shop', 'remote', 'add', 'fork', 'git@github.com:me/shop-web.git');
  assert.equal(box.status('shop').project.repository, null);
  box.git('shop', 'remote', 'add', 'origin', 'git@github.com:me/shop-web.git');
  assert.equal(box.status('shop').project.repository, 'github.com/me/shop-web');
});

test('the repository of workspace.yaml is reported normalized and without credentials', (t) => {
  const box = sandbox(t);
  box.repo('shop');
  const data = box.data('work/shop/workspace', { repository: 'https://user:s3cret@GitHub.com/Company/shop-web.git' });
  box.write('dossier-home/config.yaml', `version: 1\nbase: ${box.at('work')}\n`);
  box.connect('shop');
  const status = box.status('shop', '--known');
  assert.equal(status.project.repository, REPOSITORY);
  assert.equal(status.known[0].repository, REPOSITORY);

  box.write('work/shop/workspace/workspace.yaml',
    'version: 1\nproject:\n  id: shop\n  name: Shop\n  repository: {https://user:s3cret@github.com/company/shop-web}\n');
  const result = box.run('shop', ['--known']);
  assert.deepEqual(codes(JSON.parse(result.stdout)), ['blocking:config-invalid']);
  assert.doesNotMatch(result.stdout, /s3cret/);
  assert.equal(JSON.parse(result.stdout).problems[0].path, path.join(data, 'workspace.yaml'));
});

test('a folder of the base that cannot be opened is listed without identity', { skip: asRoot }, (t) => {
  const box = sandbox(t);
  box.repo('shop');
  box.data();
  box.write('dossier-home/config.yaml', `version: 1\nbase: ${box.at('work')}\n`);
  chmodSync(box.at('work/shop'), 0o000);
  const status = box.status('shop', '--known');
  assert.deepEqual(status.known, [{ id: null, repository: null, path: box.at('work/shop/workspace') }]);
  assert.equal(status.state, 'not-initialized');
});

test('a base that cannot be read is not shown as empty', { skip: asRoot }, (t) => {
  const box = sandbox(t);
  box.repo('shop');
  box.data();
  box.write('dossier-home/config.yaml', `version: 1\nbase: ${box.at('work')}\n`);
  chmodSync(box.at('work'), 0o000);
  const status = box.status('shop', '--known');
  assert.deepEqual(codes(status), ['blocking:not-readable']);
  assert.equal(status.problems[0].path, box.at('work'));
  assert.equal(status.state, 'blocked');
  assert.deepEqual(status.known, []);

  // A connected clone can still work: only the list is incomplete.
  box.connect('shop', box.data('elsewhere/workspace'));
  const connected = box.status('shop', '--known');
  assert.equal(connected.state, 'partial');
  assert.deepEqual(codes(connected), ['optional:not-readable']);
  assert.equal(connected.problems[0].path, box.at('work'));
  assert.match(connected.problems[0].message, /not listed as known/);
  assert.equal(box.status('shop').state, 'ready');
});

test('--known lists the base and the declared workspaces once, by real path', (t) => {
  const box = sandbox(t);
  box.repo('shop');
  const shop = box.data('work/shop/workspace');
  const tools = box.data('tools/.local/workspace/data', { id: 'tools', repository: null });
  const unnamed = path.dirname(box.write('work/unnamed/workspace/note.md', 'x'));
  box.write('work/notes/readme.md', 'not a workspace');
  box.write('work/file.md', 'x');
  box.link(box.at('work/shop'), 'work/shop-alias');
  box.link(shop, 'shortcut');
  box.write('dossier-home/config.yaml',
    `version: 1\nbase: ${box.at('work')}\nworkspaces:\n  - ${tools}\n  - ${box.at('shortcut')}\n  - ${box.at('unplugged')}\n`);
  const expected = [
    { id: 'shop', repository: REPOSITORY, path: shop },
    { id: null, repository: null, path: unnamed },
    { id: 'tools', repository: null, path: tools },
    { id: null, repository: null, path: box.at('unplugged') },
  ];
  assert.deepEqual(box.status('shop', '--known').known, expected);

  box.write('dossier-home/config.yaml',
    `---\nversion: 1\nbase: "${box.at('work')}"\nworkspaces: ["${tools}", '${box.at('shortcut')}', ${box.at('unplugged')}]\n`);
  assert.deepEqual(box.status('shop', '--known').known, expected);
});

test('private files that Git shows are optional problems', (t) => {
  const box = sandbox(t);
  box.repo('shop');
  box.data();
  box.connect('shop');
  box.write('shop/.claude/skills/dossier/SKILL.md', 'x');
  box.write('shop/CLAUDE.local.md', 'x');
  box.write('shop/.claude/skills/other/SKILL.md', 'x');
  const visible = () => box.status('shop').problems.map((p) => [p.code, path.relative(box.at('shop'), p.path)]);
  assert.deepEqual(visible(), [['visible-in-git', 'CLAUDE.local.md'], ['visible-in-git', '.claude/skills/dossier']]);
  assert.equal(box.status('shop').state, 'partial');

  box.write('shop/.git/info/exclude', '/CLAUDE.local.md\n/.claude/skills/dossier\n');
  assert.deepEqual(visible(), [['visible-in-git', '.local/workspace']]);

  // With a final slash Git would not ignore a link: the documented rule has none.
  box.write('shop/.git/info/exclude', '/.local/workspace\n/CLAUDE.local.md\n/.claude/skills/dossier\n');
  assert.equal(box.status('shop').state, 'ready');

  box.git('shop', 'add', '-f', 'CLAUDE.local.md');
  const status = box.status('shop');
  assert.deepEqual(codes(status), ['optional:visible-in-git']);
  assert.match(status.problems[0].message, /already tracks/);
});

test('every private file is checked', (t) => {
  const box = sandbox(t);
  const files = ['.local/workspace', 'AGENTS.override.md', 'CLAUDE.local.md', '.claude/skills/dossier',
    '.claude/skills/dossier-search', '.agents/skills/dossier', '.agents/skills/dossier-search'];
  box.repo('shop');
  box.write('shop/.git/info/exclude', '');
  for (const file of files) box.write(file.endsWith('.md') ? `shop/${file}` : `shop/${file}/file.md`, 'x');
  const status = box.status('shop');
  assert.deepEqual(status.problems.map((p) => p.path), files.map((file) => box.at('shop', file)));
  assert.equal(status.state, 'not-initialized');
});

test('from a worktree, the configuration of the main checkout is checked too', (t) => {
  const box = sandbox(t);
  box.repo('shop');
  box.git('shop', 'worktree', 'add', '-q', box.at('hotfix'));
  box.data();
  box.connect('shop');
  box.write('shop/.git/info/exclude', '');
  const status = box.status('hotfix');
  assert.deepEqual(codes(status), ['optional:visible-in-git']);
  assert.equal(status.problems[0].path, box.at('shop/.local/workspace'));
});

test('a private folder that cannot be opened does not stop the report', { skip: asRoot }, (t) => {
  const box = sandbox(t);
  box.repo('shop');
  box.data();
  box.connect('shop');
  box.write('shop/.claude/skills/dossier/SKILL.md', 'x');
  chmodSync(box.at('shop/.claude'), 0o000);
  assert.equal(box.status('shop').state, 'ready');
  chmodSync(box.at('shop/.claude'), 0o700);
  chmodSync(box.at('shop/.local'), 0o000);
  assert.deepEqual(codes(box.status('shop')).filter((c) => c.startsWith('blocking')), ['blocking:not-readable']);
});

test('a shared task-ledger link that Git shows is reported, its own folder is not', (t) => {
  const box = sandbox(t);
  box.repo('shop');
  box.data();
  box.connect('shop');
  box.write('shop/.local/task-ledger/config.yaml', 'x');
  assert.equal(box.status('shop').state, 'ready');
  rmSync(box.at('shop/.local/task-ledger'), { recursive: true });
  box.link(box.at('work/shop/task-ledger'), 'shop/.local/task-ledger');
  assert.deepEqual(codes(box.status('shop')), ['optional:visible-in-git']);
});

test('status never writes', (t) => {
  const box = sandbox(t);
  box.repo('shop');
  box.data();
  box.connect('shop', undefined, { link: false });
  box.git('shop', 'worktree', 'add', '-q', box.at('hotfix'));
  box.write('shop/a.txt', 'one');
  box.git('shop', 'add', 'a.txt');
  box.write('shop/a.txt', 'one');
  box.repo('new');
  mkdirSync(box.at('plain'));
  // Settings that make Git write or start a process on its own. They go last: Git obeys them at once.
  box.git('shop', 'config', 'core.untrackedCache', 'true');
  box.git('shop', 'config', 'core.fsmonitor', 'true');
  const before = snapshot(box.root);
  for (const folder of ['shop', 'hotfix', 'new', 'plain']) box.status(folder, '--known');
  assert.deepEqual(snapshot(box.root), before);
});

test('Git variables from a hook do not change the answer', (t) => {
  const box = sandbox(t);
  box.repo('shop');
  box.repo('other');
  const cases = [
    { GIT_DIR: box.at('other/.git'), GIT_WORK_TREE: box.at('other') },
    { GIT_CONFIG_COUNT: '1', GIT_CONFIG_KEY_0: 'core.worktree', GIT_CONFIG_VALUE_0: box.at('other') },
    { GIT_CONFIG_PARAMETERS: `'core.worktree'='${box.at('other')}'` },
    { GIT_TRACE: box.at('trace.log') },
  ];
  for (const extra of cases) {
    const result = box.run('shop', [], extra);
    assert.equal(JSON.parse(result.stdout).checkout.current, box.at('shop'), Object.keys(extra)[0]);
  }
  assert.equal(readdirSync(box.root).includes('trace.log'), false);
});

test('the exit code is not zero only when the script fails', (t) => {
  const box = sandbox(t);
  box.repo('shop');
  const wrong = box.run('shop', ['--fix']);
  assert.equal(wrong.status, 2);
  assert.match(wrong.stderr, /Usage/);
  const noGit = box.run('shop', [], { PATH: box.at('home') });
  assert.equal(noGit.status, 1);
  assert.equal(noGit.stdout, '');
  assert.match(noGit.stderr, /Git could not be run/);
});
