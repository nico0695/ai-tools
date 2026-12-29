#!/usr/bin/env node
// Reports where a project's Dossier data lives and what prevents using it. Read-only.
// Usage: node status.mjs [--known]

import { execFileSync } from 'node:child_process';
import { accessSync, constants, lstatSync, readdirSync, readFileSync, realpathSync, statSync } from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const TOOLS = ['task-ledger', 'sdd-lite'];
const ACCESS = ['reference', 'shared', 'by-clone', 'disabled'];
const PRIVATE = [
  '.local/workspace',
  'AGENTS.override.md',
  'CLAUDE.local.md',
  '.claude/skills/dossier',
  '.claude/skills/dossier-search',
  '.agents/skills/dossier',
  '.agents/skills/dossier-search',
];

const problems = [];
const report = (level, code, where, message) => problems.push({ level, code, path: where, message });

// --- Paths -------------------------------------------------------------------------------------

function lstat(file) {
  try {
    return lstatSync(file);
  } catch (error) {
    if (error.code === 'ENOENT' || error.code === 'ENOTDIR') return null;
    throw error;
  }
}

// For optional checks: an entry that cannot be inspected counts as absent.
function inspectable(file) {
  try {
    return lstat(file);
  } catch {
    return null;
  }
}

// Real path of `file`. The part that does not exist yet is kept as written.
function real(file) {
  try {
    return realpathSync.native(file);
  } catch {
    const parent = path.dirname(file);
    return parent === file ? file : path.join(real(parent), path.basename(file));
  }
}

// Real location of an entry, without following the entry itself when it is a link.
const located = (file) => path.join(real(path.dirname(file)), path.basename(file));

const expandHome = (value) => (/^~(?=$|[\\/])/.test(value) ? path.join(os.homedir(), value.slice(1)) : value);

function can(file, mode) {
  try {
    accessSync(file, mode);
    return true;
  } catch {
    return false;
  }
}

// --- Simple YAML: scalars, lists of scalars and one level of nesting -----------------------------

class Unrecognized extends Error {}

function stripComment(line) {
  let quote = '';
  for (let i = 0; i < line.length; i++) {
    const char = line[i];
    if (quote) {
      if ((char === '\\' && quote === '"') || (char === "'" && quote === "'" && line[i + 1] === "'")) i++;
      else if (char === quote) quote = '';
    } else if ((char === '"' || char === "'") && /(^|[\s[,])$/.test(line.slice(0, i))) quote = char;
    else if (char === '#' && (i === 0 || /\s/.test(line[i - 1]))) return line.slice(0, i);
  }
  return line;
}

// Every scalar keeps its text. `plain` tells an unquoted true or 1 from a quoted one. A lone ~ is null in YAML.
// Messages never quote the value: it could be a URL with credentials.
function scalar(text, where) {
  if (text.startsWith('"')) {
    try {
      return { text: JSON.parse(text), plain: false };
    } catch {
      throw new Unrecognized(`${where}: invalid quoted text`);
    }
  }
  if (text.startsWith("'")) {
    if (!/^'(?:[^']|'')*'$/.test(text)) throw new Unrecognized(`${where}: invalid quoted text`);
    return { text: text.slice(1, -1).replaceAll("''", "'"), plain: false };
  }
  if (/^[&*!|>{}[\]%@`,?]|^- |^-$|^~$|: |:$/.test(text)) throw new Unrecognized(`${where}: unsupported value`);
  return { text, plain: true };
}

function inlineList(text, where) {
  if (!text.endsWith(']')) throw new Unrecognized(`${where}: unclosed list`);
  const body = text.slice(1, -1).trim();
  if (!body) return [];
  const items = body.match(/\s*"(?:[^"\\]|\\.)*"|\s*'(?:[^']|'')*'|[^,]+|,/g);
  const values = [];
  let expectValue = true;
  for (const item of items.map((i) => i.trim()).filter(Boolean)) {
    if ((item === ',') === expectValue) throw new Unrecognized(`${where}: invalid list`);
    if (item !== ',') values.push(scalar(item, where));
    expectValue = !expectValue;
  }
  return values;
}

function parseYaml(source) {
  const root = new Map();
  let key = null; // top-level key still open to a list or a nested block
  let indent = null;
  const lines = source.replace(/^\uFEFF/, '').split(/\r?\n/);
  const start = lines.findIndex((line) => stripComment(line).trim());
  if (start >= 0 && lines[start].trimEnd() === '---') lines[start] = '';

  lines.forEach((original, index) => {
    const line = stripComment(original).trimEnd();
    if (!line.trim()) return;
    const where = `line ${index + 1}`;
    const depth = line.length - line.trimStart().length;
    if (line.slice(0, depth).includes('\t')) throw new Unrecognized(`${where}: tabs are not supported`);
    const text = line.trim();

    if (/^-(\s|$)/.test(text)) {
      const current = root.get(key);
      if (key === null || current instanceof Map) throw new Unrecognized(`${where}: unexpected list item`);
      if (current === null) {
        root.set(key, []);
        indent = depth;
      } else if (depth !== indent) throw new Unrecognized(`${where}: unexpected indentation`);
      const item = text.slice(1).trim();
      if (!item) throw new Unrecognized(`${where}: empty list item`);
      root.get(key).push(scalar(item, where));
      return;
    }

    const pair = /^([A-Za-z0-9_-]+):(?:\s+(.*))?$/.exec(text);
    if (!pair) throw new Unrecognized(`${where}: not recognized`);
    const [, name, rest = ''] = pair;
    const value = !rest ? null : rest.startsWith('[') ? inlineList(rest, where) : scalar(rest, where);

    let target = root;
    if (depth > 0) {
      if (key === null || Array.isArray(root.get(key))) throw new Unrecognized(`${where}: unexpected indentation`);
      if (root.get(key) === null) {
        root.set(key, new Map());
        indent = depth;
      }
      if (depth !== indent) throw new Unrecognized(`${where}: only one level of nesting is supported`);
      target = root.get(key);
    }
    if (target.has(name)) throw new Unrecognized(`${where}: "${name}" is repeated`);
    target.set(name, value);
    if (depth === 0) key = value === null ? name : null;
  });
  return root;
}

// --- Configuration files -------------------------------------------------------------------------

const is = {
  version: (v) => v?.plain && v.text === '1',
  text: (v) => typeof v?.text === 'string' && v.text.trim() !== '',
  id: (v) => is.text(v) && /^[a-z0-9]+(-[a-z0-9]+)*$/.test(v.text),
  flag: (v) => v?.plain && (v.text === 'true' || v.text === 'false'),
  mode: (v) => v?.text === 'shared' || v?.text === 'local',
  access: (v) => ACCESS.includes(v?.text),
  path: (v) => is.text(v) && path.isAbsolute(expandHome(v.text)),
  paths: (v) => Array.isArray(v) && v.every(is.path),
};

const byTool = (check) => Object.fromEntries(TOOLS.map((tool) => [`${tool}?`, check]));

// Nested objects are sections. A name ending in "?" is optional.
const WORKSPACE = {
  version: is.version,
  project: { id: is.id, name: is.text, 'repository?': is.text },
  'preferences?': { 'analysis_date_prefix?': is.flag },
  'integrations?': byTool(is.access),
};
const CHECKOUT = {
  version: is.version,
  project: is.id,
  mode: is.mode,
  'data?': is.path,
  'integrations?': byTool(is.path),
};
const CONFIG = { version: is.version, 'base?': is.path, 'workspaces?': is.paths };

function validate(values, shape, prefix = '') {
  const known = new Map(Object.entries(shape).map(([name, rule]) => [name.replace('?', ''), { rule, optional: name.endsWith('?') }]));
  for (const name of values.keys()) {
    if (!known.has(name)) throw new Unrecognized(`"${prefix}${name}" is not a known field`);
  }
  const result = {};
  for (const [name, { rule, optional }] of known) {
    const value = values.get(name) ?? null;
    if (value === null) {
      if (!optional) throw new Unrecognized(`"${prefix}${name}" is missing`);
    } else if (typeof rule === 'object') {
      if (!(value instanceof Map)) throw new Unrecognized(`"${prefix}${name}" must be a section`);
      result[name] = validate(value, rule, `${prefix}${name}.`);
    } else {
      if (!rule(value)) throw new Unrecognized(`"${prefix}${name}" has a value that is not valid`);
      result[name] = Array.isArray(value) ? value.map((v) => v.text) : value.text;
    }
  }
  return result;
}

// { found: false } | { found: true, values } | { found: true, code, message }
function load(file, shape) {
  let source;
  try {
    if (!lstat(file)) return { found: false };
    source = readFileSync(file, 'utf8');
  } catch (error) {
    if (error.code === 'EACCES' || error.code === 'EPERM') {
      return { found: true, code: 'not-readable', message: `${path.basename(file)} cannot be read: permission denied.` };
    }
    return { found: true, code: 'config-invalid', message: `${path.basename(file)} is not a readable file (${error.code}).` };
  }
  try {
    const values = validate(parseYaml(source), shape);
    if (shape === CHECKOUT) {
      if (values.mode === 'shared' && !values.data) throw new Unrecognized('"data" is missing');
      if (values.mode === 'local' && values.data) throw new Unrecognized('"data" is not used in local mode');
    }
    return { found: true, values };
  } catch (error) {
    if (!(error instanceof Unrecognized)) throw error;
    return { found: true, code: 'config-invalid', message: `${path.basename(file)} is not valid: ${error.message}.` };
  }
}

// --- Git -----------------------------------------------------------------------------------------

// Inherited variables could make Git answer about another repository, as in a hook, or write a trace file.
// Only the ones that locate the user's configuration are kept.
const gitEnv = Object.fromEntries(Object.entries(process.env)
  .filter(([name]) => !name.startsWith('GIT_') || /^GIT_CONFIG_(GLOBAL|SYSTEM|NOSYSTEM)$/.test(name)));
Object.assign(gitEnv, { LC_ALL: 'C', GIT_OPTIONAL_LOCKS: '0' });

function git(cwd, ...args) {
  try {
    const out = execFileSync('git', ['-c', 'core.fsmonitor=false', ...args], {
      cwd, env: gitEnv, encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'], maxBuffer: 64 * 1024 * 1024,
    });
    return { ok: true, out: out.replace(/\r?\n$/, '') };
  } catch (error) {
    if (typeof error.status !== 'number') throw new Error(`Git could not be run: ${error.message}`);
    return { ok: false, error: String(error.stderr).trim() };
  }
}

const checkoutFile = (root) => path.join(root, '.local', 'workspace', 'checkout.yaml');

// The parent of a .git folder is not a checkout when that folder was put there with --separate-git-dir. It shows
// in the index: Git expects files on disk and none is there. A main checkout without files expects none, because
// it was cloned with --no-checkout or is sparse, or it is already connected. Without any file in the repository
// both layouts are identical, and the folder is taken for the main checkout.
function onlyHostsGit(folder, commonDir) {
  const entries = (git(folder, `--git-dir=${commonDir}`, 'ls-files', '-z', '-t').out ?? '').split('\0').filter(Boolean);
  const expected = entries.filter((entry) => !entry.startsWith('S ')).map((entry) => entry.slice(2));
  return expected.length > 0 && !inspectable(checkoutFile(folder))
    && !expected.some((name) => inspectable(path.join(folder, name)));
}

function findCheckout(cwd) {
  const top = git(cwd, 'rev-parse', '--show-toplevel');
  if (!top.ok || !top.out) return { error: top.error ?? '' };
  const current = real(top.out);
  const gitDir = real(path.resolve(current, git(current, 'rev-parse', '--git-dir').out));
  const commonDir = real(path.resolve(current, git(current, 'rev-parse', '--git-common-dir').out));
  if (gitDir === commonDir) return { current, main: current, worktree: false };

  // A linked worktree. A bare repository has no main checkout, so the worktree stands on its own.
  const setting = (...args) => git(current, `--git-dir=${commonDir}`, 'config', ...args).out;
  const declared = setting('core.worktree');
  let main = null;
  if (setting('--bool', 'core.bare') !== 'true') {
    if (declared) main = path.resolve(commonDir, declared);
    else if (path.basename(commonDir) === '.git') main = path.dirname(commonDir);
  }
  if (main && onlyHostsGit(main, commonDir)) main = null;
  return { current, main: main ? real(main) : current, worktree: true };
}

// Server and full path, in lowercase, without protocol, user, credentials or ".git".
// A remote with no server, such as a local folder, has no identity to share. Neither has one with an @ left in
// the path: the URL may be malformed and that text may be part of a password.
function normalizeRemote(url) {
  let host;
  let repo;
  const withProtocol = /^([a-z][a-z0-9+.-]*):\/\/(?:[^/]*@)?([^/]*)\/(.*)$/i.exec(url);
  if (withProtocol) {
    const [, protocol, server, rest] = withProtocol;
    if (protocol.toLowerCase() === 'file') return null;
    const usual = { ssh: ':22', https: ':443', http: ':80', git: ':9418' }[protocol.toLowerCase()];
    host = usual && server.endsWith(usual) ? server.slice(0, -usual.length) : server;
    repo = rest;
  } else {
    const scp = /^(?:[^@/\\[\]]*@)?(\[[^\]@/]+\]|[^:/\\@[\]]{2,}):(.+)$/.exec(url);
    if (!scp) return null;
    [, host, repo] = scp;
  }
  if (repo.includes('@') || !/^(\[[0-9a-f:.]+\]|[^\s:@[\]]+)(:\d+)?$/i.test(host)) return null;
  repo = repo.replace(/[?#].*$/, '').replace(/\/{2,}/g, '/').replace(/^\/|\/$/g, '').replace(/\.git$/i, '');
  return repo ? `${host}/${repo}`.toLowerCase() : null;
}

// `origin`, or the only remote. With several and no `origin` the user has to choose.
function findRepository(root) {
  const remotes = (git(root, 'remote').out ?? '').split(/\r?\n/).filter(Boolean);
  const name = remotes.includes('origin') ? 'origin' : remotes.length === 1 ? remotes[0] : null;
  const url = name && git(root, 'remote', 'get-url', name);
  return url?.ok ? normalizeRemote(url.out.split(/\r?\n/)[0]) : null;
}

// workspace.yaml already has the normalized form. A full URL written by hand is normalized too.
function storedRepository(value) {
  if (!value) return null;
  return /:\/\/|@/.test(value) ? normalizeRemote(value) : value.toLowerCase();
}

function checkVisibility(root, names) {
  const present = names.filter((name) => inspectable(path.join(root, name)));
  if (!present.length) return;
  const list = (...args) => (git(root, '--literal-pathspecs', 'ls-files', '-z', ...args, '--', ...present).out ?? '')
    .split('\0').filter(Boolean);
  const tracked = list('--cached');
  const untracked = list('--others', '--exclude-standard');
  for (const name of present) {
    const covers = (file) => file === name || file.startsWith(`${name}/`);
    const where = located(path.join(root, name));
    if (tracked.some(covers)) {
      report('optional', 'visible-in-git', where, `${name} should be private, but Git already tracks it.`);
    } else if (untracked.some(covers)) {
      report('optional', 'visible-in-git', where, `${name} should be private, but Git shows it as a new file.`);
    }
  }
}

// --- Data ----------------------------------------------------------------------------------------

function inspectLink(link, dataPath) {
  const info = lstat(link);
  const where = located(link);
  if (!info) return { state: 'missing', where, message: 'The data link is missing. Dossier still works.' };
  if (info.isSymbolicLink()) {
    let target;
    try {
      target = realpathSync.native(link);
    } catch {
      return { state: 'broken', where, message: 'The data link leads nowhere. Dossier still works.' };
    }
    if (target === dataPath) return { state: 'ok' };
    return { state: 'wrong', where, message: `The data link leads to ${target}. The configured data is used instead.` };
  }
  if (info.isDirectory() && can(link, constants.R_OK) && !readdirSync(link).length) {
    return { state: 'missing', where, message: 'There is an empty folder where the data link goes. Dossier still works.' };
  }
  return { state: 'wrong', where, message: 'There is content where the data link goes. The configured data is used instead.' };
}

function inspectData(root, checkout) {
  const link = path.join(root, '.local', 'workspace', 'data');
  const shared = checkout.mode === 'shared';
  const wanted = shared ? path.resolve(expandHome(checkout.data)) : link;
  const data = { mode: checkout.mode, path: real(wanted), readable: false, writable: false, link: 'none' };

  const linkState = shared ? inspectLink(link, data.path) : null;
  if (linkState) data.link = linkState.state;

  // In local mode the folder belongs to the clone: a link there would send the data elsewhere.
  if (!shared && lstat(link)?.isSymbolicLink()) {
    report('blocking', 'data-missing', located(link), 'Local mode expects a real data folder in this clone, but there is a link.');
    return { data };
  }
  let info;
  try {
    info = statSync(wanted);
  } catch (error) {
    if (error.code === 'EACCES' || error.code === 'EPERM') {
      report('blocking', 'not-readable', data.path, 'The data folder cannot be reached: permission denied.');
    } else {
      report('blocking', 'data-missing', data.path, 'The data folder is not where the configuration says.');
    }
    return { data };
  }
  if (!info.isDirectory()) {
    report('blocking', 'data-missing', data.path, 'The configured data path is not a folder.');
    return { data };
  }

  if (linkState && linkState.state !== 'ok') report('optional', `link-${linkState.state}`, linkState.where, linkState.message);
  data.readable = can(data.path, constants.R_OK | constants.X_OK);
  data.writable = can(data.path, constants.W_OK | constants.X_OK);
  if (!data.readable) {
    report('blocking', 'not-readable', data.path, 'The data folder cannot be read.');
    return { data };
  }
  if (!data.writable) report('blocking', 'not-writable', data.path, 'The data folder can be read but not written.');

  const file = path.join(data.path, 'workspace.yaml');
  const identity = load(file, WORKSPACE);
  if (!identity.found) {
    report('blocking', 'identity-mismatch', file, 'The data has no workspace.yaml, so the project it belongs to is unknown.');
  } else if (identity.code) {
    report('blocking', identity.code, file, identity.message);
  } else if (identity.values.project.id !== checkout.project) {
    report('blocking', 'identity-mismatch', file,
      `This clone is set to project "${checkout.project}", but the data belongs to "${identity.values.project.id}".`);
  } else {
    return { data, workspace: identity.values };
  }
  return { data };
}

// Workspaces in <base>/*/workspace plus the declared ones, without walking the disk. One that cannot
// be identified or opened is listed without id, so nobody mistakes its folder for a free one.
function listKnown(config, initialized) {
  const base = path.resolve(expandHome(config.base ?? path.join('~', 'Workspaces')));
  let entries = [];
  try {
    entries = readdirSync(base).filter((name) => !name.startsWith('.')).sort();
  } catch (error) {
    // Without a base folder only the declared workspaces are known.
    if (error.code !== 'ENOENT' && error.code !== 'ENOTDIR') {
      if (initialized) {
        report('optional', 'not-readable', real(base),
          'The base folder cannot be read, so its workspaces are not listed as known. The data of this clone is not affected.');
      } else {
        report('blocking', 'not-readable', real(base),
          'The base folder cannot be read, so a workspace of this project may already exist there.');
      }
    }
  }
  const inBase = entries.map((name) => path.join(base, name, 'workspace')).filter((folder) => {
    try {
      return statSync(folder).isDirectory();
    } catch (error) {
      return error.code === 'EACCES' || error.code === 'EPERM';
    }
  });
  const declared = (config.workspaces ?? []).map((folder) => path.resolve(expandHome(folder)));
  return [...new Set([...inBase, ...declared].map(real))].map((folder) => {
    let project;
    try {
      project = load(path.join(folder, 'workspace.yaml'), WORKSPACE).values?.project;
    } catch {
      // Not reachable: listed without identity.
    }
    return { id: project?.id ?? null, repository: storedRepository(project?.repository), path: folder };
  });
}

// --- Report --------------------------------------------------------------------------------------

function diagnose(known) {
  const result = { version: 1, state: 'ready', project: null, checkout: null, data: null, config: null, problems };

  const home = process.env.DOSSIER_HOME ? path.resolve(expandHome(process.env.DOSSIER_HOME)) : path.join(os.homedir(), '.config', 'dossier');
  const configFile = path.join(home, 'config.yaml');
  const config = load(configFile, CONFIG);
  if (config.found) result.config = real(configFile);
  if (config.code) report('blocking', config.code, located(configFile), config.message);

  const checkout = findCheckout(process.cwd());
  let initialized = false;
  if (checkout.error !== undefined) {
    const unknown = !checkout.error || /not a git repository|must be run in a work tree/i.test(checkout.error);
    report('blocking', 'no-git', real(process.cwd()),
      unknown ? 'This folder is not inside a Git working copy.' : `Git could not open this repository: ${checkout.error}`);
  } else {
    result.checkout = checkout;
    // A worktree uses the configuration of the main checkout, unless it has its own.
    const own = load(checkoutFile(checkout.current), CHECKOUT);
    const root = own.found ? checkout.current : checkout.main;
    const settings = own.found || root === checkout.current ? own : load(checkoutFile(root), CHECKOUT);
    const repository = findRepository(checkout.current);
    result.project = { repository };
    initialized = settings.found;

    if (settings.code) {
      report('blocking', settings.code, located(checkoutFile(root)), settings.message);
    } else if (settings.found) {
      const { data, workspace } = inspectData(root, settings.values);
      result.data = data;
      result.project = workspace
        ? { id: workspace.project.id, name: workspace.project.name, repository: storedRepository(workspace.project.repository) }
        : { id: settings.values.project, repository };
    }

    const ledger = path.join('.local', 'task-ledger');
    const names = inspectable(path.join(checkout.current, ledger))?.isSymbolicLink() ? [...PRIVATE, '.local/task-ledger'] : PRIVATE;
    checkVisibility(checkout.current, names);
    if (root !== checkout.current) checkVisibility(root, ['.local/workspace']);
  }

  const workspaces = known && (config.code ? [] : listKnown(config.values ?? {}, initialized));
  if (problems.some((p) => p.level === 'blocking')) result.state = 'blocked';
  else if (!initialized) result.state = 'not-initialized';
  else if (problems.length) result.state = 'partial';
  if (known) result.known = workspaces;
  return result;
}

const args = process.argv.slice(2);
if (args.some((arg) => arg !== '--known')) {
  process.stderr.write('Usage: node status.mjs [--known]\n');
  process.exitCode = 2;
} else {
  try {
    process.stdout.write(`${JSON.stringify(diagnose(args.includes('--known')), null, 2)}\n`);
  } catch (error) {
    process.stderr.write(`status failed: ${error.message}\n`);
    process.exitCode = 1;
  }
}
