import { existsSync, lstatSync, readdirSync, realpathSync } from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { bold, dim, fit, log, ok, tilde, warn } from '../ui/output.js';
import { confirm, isCancel, isInteractive, multiselect, select } from '../ui/prompt.js';
import { createContext, dataHome, projectRoot, REPO, resolveBase, samePath, targetDir, targetId } from './context.js';
import { installUnit, remove } from './fsops.js';
import { listTargets, loadManifest, relPath, removeEntry, saveManifest, setEntry } from './manifest.js';
import { MARKS, buildPlan, unitState } from './plan.js';
import { defaultProviders, offeredProviders } from './providers.js';

const STATE_ORDER = ['up to date', 'update', 'unmanaged', 'missing', 'new'];
const MARK_PRIORITY = ['unmanaged', 'update', 'missing', 'up to date'];
const LEGEND = '  = up to date · * update available · ~ unmanaged (not installed by this tool) · ! missing on disk';
const HINT_STATUS = 'See --status';
const HINTS = `${HINT_STATUS} · remove with --uninstall`;

const cols = () => process.stdout.columns || 100;
const defaultGroups = (installer) => new Set((installer.groups ?? []).filter((g) => g.default).map((g) => g.id));
const tag = (installer, item) => (!item.group || defaultGroups(installer).has(item.group) ? '' : item.group.slice(0, 3));

const scopesOf = (installer, item) => item.scopes ?? installer.scopes;
const existingOf = (installer, item) => item.existing ?? installer.existing ?? 'unmanaged';
const scopeFlag = (args) => (args.user ? 'user' : args.project !== undefined ? 'project' : undefined);

function orderedItems(installer) {
  const items = installer.items();
  const groups = installer.groups ?? [];
  return [...items.filter((i) => !groups.some((g) => g.id === i.group)), ...groups.flatMap((g) => items.filter((i) => i.group === g.id))];
}

function groupStates(states) {
  return STATE_ORDER.map((state) => {
    const matched = states.filter((s) => s.state === state);
    if (!matched.length) return '';
    const providers = new Set(matched.map((s) => s.provider || 'project'));
    return `${state}: ${[...providers].join(', ')}`;
  }).filter(Boolean).join(' · ');
}

function openTarget(scope, base, { readOnly = false } = {}) {
  const dir = targetDir(targetId(scope, base));
  return { dir, manifest: loadManifest(dir, { scope, base }, { readOnly }) };
}

function presence(installer, item, scope, base, manifest) {
  const ctx = createContext({ scope, base, repo: REPO, providers: installer.providers });
  return installer.units(item, ctx)
    .map((unit) => ({ provider: unit.provider, state: unitState(unit, manifest, base, existingOf(installer, item)) }))
    .filter((p) => p.state !== 'new');
}

async function chooseScope(installer, args, interactive) {
  const flag = scopeFlag(args);
  if (flag && !installer.scopes.includes(flag)) throw new Error(`${installer.id} cannot be installed with --${flag}`);
  if (flag) return flag;
  if (installer.scopes.length === 1) return installer.scopes[0];
  if (installer.defaultScope) return installer.defaultScope;
  if (!interactive) throw new Error('use --user or --project PATH');
  return askScope();
}

function askScope() {
  const project = projectRoot(process.cwd());
  const isSelf = samePath(project, REPO);
  return select({
    message: 'Where to install?',
    options: [
      { value: 'project', label: 'project', hint: `${tilde(project)}${isSelf ? '  (this is the ai-tools repo)' : ''}` },
      { value: 'user', label: 'user', hint: `${tilde(resolveBase('user'))} (all your projects)` },
    ],
    initialValue: isSelf ? 'user' : 'project',
  });
}

async function chooseItems(installer, args, interactive, scope, base, manifest) {
  const all = orderedItems(installer);
  const items = all.filter((i) => scopesOf(installer, i).includes(scope));
  const ids = args.items ?? args.skills;
  if (ids) {
    const unknown = ids.find((id) => !all.some((i) => i.id === id));
    if (unknown) throw new Error(`unknown item: ${unknown} (try --list)`);
    const excluded = ids.filter((id) => !items.some((i) => i.id === id));
    if (excluded.length) throw new Error(`${excluded.join(', ')} cannot be installed with --${scope} (use ${scope === 'user' ? '--project PATH' : '--user'})`);
    return items.filter((i) => ids.includes(i.id));
  }
  if (args.all) return items.filter((i) => args.experimental || !tag(installer, i));
  if (items.length === 1) return items;
  if (!interactive && items.some((i) => i.default)) return items.filter((i) => i.default);
  if (!interactive) throw new Error('use --skills or --all');
  const options = [];
  let marked = false;
  for (const item of items) {
    const group = installer.groups?.find((g) => g.id === item.group);
    if (group && !group.default && !options.some((o) => o.value === group.id)) {
      options.push({ value: group.id, label: group.note ?? group.id, header: true });
    }
    const states = presence(installer, item, scope, base, manifest);
    const worst = MARK_PRIORITY.find((s) => states.some((p) => p.state === s));
    marked ||= Boolean(worst);
    const providers = states.length ? `[${[...new Set(states.map((s) => s.provider))].join(',')}] ` : '';
    options.push({ value: item.id, label: item.id, mark: worst && MARKS[worst], hint: providers + item.description });
  }
  const picked = await multiselect({
    message: `${installer.label} to install in ${tilde(base)}`,
    options,
    initialValues: items.filter((i) => !tag(installer, i)).map((i) => i.id),
    footer: marked ? LEGEND : undefined,
  });
  return isCancel(picked) ? picked : items.filter((i) => picked.includes(i.id));
}

async function chooseProviders(installer, args, interactive, scope, base) {
  const defaults = defaultProviders(scope, base).filter((id) => installer.providers.includes(id));
  if (args.providers) {
    const unknown = args.providers.find((id) => !installer.providers.includes(id));
    if (unknown) throw new Error(`unknown provider: ${unknown} (options: ${installer.providers.join(', ')})`);
    return [...new Set(args.providers)];
  }
  if (!interactive) return defaults;
  const ctx = createContext({ scope, base, repo: REPO, providers: [] });
  const offered = offeredProviders(scope, base).filter((id) => installer.providers.includes(id));
  return multiselect({
    message: 'For which agents?',
    options: offered.map((id) => {
      const detected = existsSync(ctx.providerDir(id));
      return { value: id, label: id, hint: `${tilde(ctx.providerDir(id))}${detected ? '  (detected)' : ''}` };
    }),
    initialValues: defaults,
  });
}

// Where a copy in `scope` can be: for projects, the current one and those where this tool installed something.
function knownBases(scope) {
  if (scope === 'user') return existsSync(os.homedir()) ? [resolveBase('user')] : [];
  const recorded = listTargets(dataHome()).filter((t) => t.id !== 'user' && t.base);
  return [...new Set([projectRoot(process.cwd()), ...recorded.map((t) => t.base)])];
}

// Looking at another scope only informs: whatever cannot be read counts as not found.
function isThere(p) {
  try {
    return Boolean(lstatSync(p));
  } catch {
    return false;
  }
}

// The same folder can be reached by two paths, when an agent folder is a link to another.
function realPlace(p) {
  try {
    return path.join(realpathSync(path.dirname(p)), path.basename(p));
  } catch {
    return p;
  }
}

function warnOtherScope(installer, items, scope, base) {
  const scoped = items.filter((i) => i.scopes?.length > 1);
  if (!scoped.length) return;
  const other = scope === 'user' ? 'project' : 'user';
  const here = createContext({ scope, base, repo: REPO, providers: installer.providers });
  const own = new Set(scoped.flatMap((i) => installer.units(i, here)).map((u) => realPlace(u.dest)));
  for (const otherBase of knownBases(other).filter((b) => !samePath(b, base))) {
    const ctx = createContext({ scope: other, base: otherBase, repo: REPO, providers: installer.providers });
    for (const item of scoped) {
      const found = installer.units(item, ctx).map((u) => u.dest).filter((p) => isThere(p) && !own.has(realPlace(p)));
      if (!found.length) continue;
      const where = other === 'user' ? 'for your user' : `in the project ${tilde(otherBase)}`;
      warn([
        `${item.id} was also found ${where}. Keep it in one scope: an agent that reads both may see it twice or in two versions.`,
        'If both are in place, delete by hand the one you do not want: this tool removes neither. The other copy is in:',
        ...found.map((p) => `  ${tilde(p)}`),
      ].join('\n'));
    }
  }
}

function printPlan(installer, plan, items, base, scope, providers) {
  log();
  log(`${bold('Plan')}  ${tilde(base)} (${scope}) · ${providers.join(', ') || 'project'}`);
  for (const item of items) {
    const pkg = plan.filter((u) => u.item === item.id && !u.provider);
    const agents = plan.filter((u) => u.item === item.id && u.provider);
    const tagText = tag(installer, item).padEnd(4);
    if (pkg.length) {
      const line = pkg.every((s) => s.state === pkg[0].state) ? pkg[0].state : groupStates(pkg);
      log(`  ${item.id.padEnd(26)} ${tagText} ${line}`);
    }
    if (agents.length) {
      const states = agents.map((u) => ({ provider: u.provider, state: u.state }));
      const line = groupStates(states);
      log(`  ${item.id.padEnd(26)} ${tagText} ${line}`);
    }
  }
  if (plan.some((u) => u.state === 'unmanaged')) log(dim('  unmanaged = exists with that name but was not installed by this tool'));
  log();
}

// Returns true to proceed, 'overwrite' to also replace unmanaged copies, false to stop.
async function approve(args, plan) {
  const hasUnmanaged = plan.some((u) => u.state === 'unmanaged');
  if (args.yes) return args.force ? 'overwrite' : true;
  if (!isInteractive()) throw new Error('add -y to confirm');
  if (hasUnmanaged && !args.force) {
    const answer = await select({
      message: 'Proceed?',
      options: [
        { value: true, label: 'Yes, skip unmanaged' },
        { value: 'overwrite', label: 'Overwrite (backup kept)' },
        { value: false, label: 'Cancel' },
      ],
      initialValue: true,
    });
    return isCancel(answer) ? false : answer;
  }
  const answer = await confirm({ message: 'Proceed?' });
  return isCancel(answer) || !answer ? false : args.force ? 'overwrite' : true;
}

const entryOf = (installer, unit, base) => ({
  installer: installer.id, item: unit.item, provider: unit.provider, kind: unit.kind, path: relPath(base, unit.dest),
});

export async function runInstall(installer, args) {
  const interactive = isInteractive() && !args.yes;
  let scope = await chooseScope(installer, args, interactive);
  if (isCancel(scope)) return cancelled();
  let base = resolveBase(scope, args.project);
  if (installer.allowSelf === false && samePath(base, REPO)) {
    const userToo = args.items?.every((id) => installer.items().some((i) => i.id === id && i.scopes?.includes('user')));
    throw new Error(`${installer.id} cannot be installed into the ai-tools repo (use --project PATH${userToo ? ' or --user' : ''})`);
  }
  let { dir, manifest } = openTarget(scope, base);

  let items = await chooseItems(installer, args, interactive, scope, base, manifest);
  if (isCancel(items)) return cancelled();
  if (!items.length) return nothing('nothing selected');
  if (interactive && !scopeFlag(args) && installer.defaultScope && items.every((i) => scopesOf(installer, i).length > 1)) {
    scope = await askScope();
    if (isCancel(scope)) return cancelled();
    base = resolveBase(scope);
    ({ dir, manifest } = openTarget(scope, base));
  }
  const providers = await chooseProviders(installer, args, interactive, scope, base);
  if (isCancel(providers)) return cancelled();
  if (!providers.length && !installer.allowEmptyProviders) return nothing('no agent selected');

  const ctx = createContext({ scope, base, repo: REPO, providers });
  const plan = items.flatMap((item) => buildPlan(installer.units(item, ctx), manifest, base, existingOf(installer, item)));
  const empty = items.filter((i) => !plan.some((u) => u.item === i.id));
  empty.forEach((i) => warn(`${i.id}: no agent selected, skipped`));
  items = items.filter((i) => !empty.includes(i));
  if (!plan.length) return 0;
  printPlan(installer, plan, items, base, scope, providers);
  warnOtherScope(installer, items, scope, base);

  if (plan.every((u) => u.state === 'up to date')) {
    plan.forEach((u) => setEntry(manifest, entryOf(installer, u, base)));
    saveManifest(dir, manifest);
    log('Everything up to date.');
    logNext(installer, ctx, items, { upToDate: true });
    return 0;
  }
  const decision = await approve(args, plan);
  if (!decision) return cancelled();
  const overwrite = decision === 'overwrite';

  const backupRoot = path.join(dir, 'backup');
  let backupCleared = false;
  let failed = 0;
  const label = (unit) => `${unit.item} (${unit.provider})`;
  // The folders of an item for one agent go together: one that is not ours leaves out the rest.
  const foreign = new Set(overwrite ? [] : plan.filter((u) => u.state === 'unmanaged').map(label));
  const skipped = new Set();
  const incomplete = new Set();
  const done = new Set();
  for (const unit of plan) {
    if (unit.state === 'up to date') {
      setEntry(manifest, entryOf(installer, unit, base));
      continue;
    }
    if (foreign.has(label(unit))) {
      skipped.add(label(unit));
      continue;
    }
    // Only this run's replacements are kept: the previous backup goes once, before the first one.
    if (!backupCleared && (unit.state === 'update' || unit.state === 'unmanaged')) {
      remove(backupRoot);
      backupCleared = true;
    }
    try {
      installUnit(unit, path.join(backupRoot, relPath(base, unit.dest)));
      setEntry(manifest, entryOf(installer, unit, base));
      done.add(unit.item);
      ok(`${unit.item} -> ${tilde(unit.dest)}`);
    } catch (err) {
      failed++;
      if (items.find((i) => i.id === unit.item).together) incomplete.add(label(unit));
      warn(`could not install ${unit.item} in ${tilde(unit.dest)}: ${err.message}`);
    }
  }
  saveManifest(dir, manifest);

  const upToDate = items.filter((i) => plan.filter((u) => u.item === i.id).every((u) => u.state === 'up to date'));
  log();
  log(`${bold('Done')}  ${done.size} installed or updated${upToDate.length ? ` · ${upToDate.length} up to date` : ''}`);
  if (skipped.size) warn(`skipped (unmanaged): ${[...skipped].join(', ')}  (--force to overwrite)`);
  for (const name of skipped) {
    const units = plan.filter((u) => label(u) === name);
    if (units.length < 2) continue;
    warn([
      `${name}: its ${units.length} folders are installed together, and these were not installed by this tool. Delete them or use --force:`,
      ...units.filter((u) => u.state === 'unmanaged').map((u) => `  ${tilde(u.dest)}`),
    ].join('\n'));
  }
  const backedUp = backupCleared && existsSync(backupRoot);
  const toSave = incomplete.size && backedUp && hasFiles(backupRoot);
  for (const name of incomplete) {
    const save = toSave ? `.\nBefore that, save what you need from ${tilde(backupRoot)}: the next run can delete it` : '';
    warn(`${name}: incomplete. Its folders only work together: fix the problem above and run this again${save}`);
  }
  if (backedUp) log(dim(`Replaced copies kept in ${tilde(backupRoot)}`));
  const partial = new Set(plan.filter((u) => incomplete.has(label(u))).map((u) => u.item));
  logNext(installer, ctx, items.filter((i) => done.has(i.id) && !partial.has(i.id)));
  logNext(installer, ctx, upToDate, { upToDate: true });
  log(dim(items.every((i) => i.allowUninstall === false) ? HINT_STATUS : HINTS));
  return incomplete.size || (!done.size && (skipped.size || failed)) ? 1 : 0;
}

// A folder that cannot be read counts as having something.
function hasFiles(dir) {
  try {
    return readdirSync(dir, { withFileTypes: true }).some((e) => !e.isDirectory() || hasFiles(path.join(dir, e.name)));
  } catch {
    return true;
  }
}

function logNext(installer, ctx, items, opts) {
  installer.nextSteps?.(ctx, items, opts).forEach((line) => log(dim(line)));
}

export async function runUninstall(installer, args) {
  if (installer.allowUninstall === false) throw new Error(`${installer.id} cannot be uninstalled`);
  const interactive = isInteractive() && !args.yes;
  const scope = await chooseScope(installer, args, interactive);
  if (isCancel(scope)) return cancelled();
  const base = resolveBase(scope, args.project);
  const { dir, manifest } = openTarget(scope, base);
  const targets = manifest.entries.filter((e) => e.installer === installer.id && (!args.skills || args.skills.includes(e.item)));
  if (!targets.length) {
    throw new Error(`nothing installed by this tool in ${tilde(base)}${args.skills ? ` for: ${args.skills.join(', ')}` : ''}`);
  }

  log(bold(`Will remove from ${tilde(base)}`));
  targets.forEach((e) => log(`  ${e.path}`));
  if (!args.yes) {
    if (!isInteractive()) throw new Error('add -y to confirm');
    const answer = await confirm({ message: 'Remove?' });
    if (isCancel(answer) || !answer) return cancelled();
  }
  for (const entry of targets) {
    const abs = path.join(base, entry.path);
    if (lstatSync(abs, { throwIfNoEntry: false })) {
      remove(abs);
      ok(`removed ${tilde(abs)}`);
    } else {
      warn(`not on disk, dropped from the manifest: ${tilde(abs)}`);
    }
    removeEntry(manifest, entry.path);
  }
  saveManifest(dir, manifest);
  log('Done.');
  if (manifest.entries.length) log(dim('Other entries remain registered: see --status'));
  return 0;
}

export function printList(installer, args) {
  const items = orderedItems(installer).filter((i) => !args.user || scopesOf(installer, i).includes('user'));
  const groups = installer.groups ?? [];
  const sections = [
    { title: installer.label, isDefault: true, members: items.filter((i) => !groups.some((g) => g.id === i.group)) },
    ...groups.map((g) => ({
      title: `${installer.label} · ${g.note ?? g.id}`,
      isDefault: g.default,
      members: items.filter((i) => i.group === g.id),
    })),
  ].filter((s) => s.members.length);
  sections.forEach((section, i) => {
    if (i) log();
    log(bold(section.title));
    section.members.forEach((item) => log(fit(`  ${item.id.padEnd(26)} ${item.description}`, cols() - 1)));
    if (!section.isDefault) log(dim('  (install with --skills or with --all --experimental)'));
  });
  return 0;
}

// `skipSelf` leaves out the project when it is this repo and the installer does not admit it.
export function printStatus(installer, args, { footer = true, skipSelf = false } = {}) {
  const targets = [];
  if (installer.scopes.includes('project')) {
    const base = resolveBase('project', args.project);
    if (!(skipSelf && installer.allowSelf === false && samePath(base, REPO))) targets.push(['Project', 'project', base]);
  }
  // With a default scope, the user folder is secondary: a problem there does not stop the report.
  const secondary = Boolean(installer.defaultScope);
  if (installer.scopes.includes('user')) {
    (secondary ? knownBases('user') : [resolveBase('user')]).forEach((base) => targets.push(['User', 'user', base]));
  }
  for (const [label, scope, base] of targets) {
    const { manifest } = openTarget(scope, base, { readOnly: true });
    log(`${bold(label)}  ${tilde(base)}${secondary && scope === 'user' ? ` · ${installer.id}` : ''}`);
    let count = 0;
    let unread = false;
    for (const item of orderedItems(installer).filter((i) => scopesOf(installer, i).includes(scope))) {
      let states;
      try {
        states = presence(installer, item, scope, base, manifest);
      } catch (err) {
        if (!secondary || scope !== 'user') throw err;
        unread = true;
        warn(`could not check ${item.id} in ${tilde(base)}: ${err.message}`);
        continue;
      }
      if (!states.length) continue;
      count++;
      log(`  ${item.id.padEnd(26)} ${tag(installer, item).padEnd(4)} ${groupStates(states)}`);
    }
    if (!count && !unread) log(dim('  (nothing installed)'));
    log();
  }
  if (!footer) return 0;
  printStatusFooter();
  return 0;
}

function printStatusFooter() {
  const stale = listTargets(dataHome()).filter((t) => t.base && !existsSync(t.base));
  stale.forEach((t) => warn(`destination no longer exists: ${tilde(t.base)} (data in ${tilde(targetDir(t.id))})`));
  log(dim('unmanaged = exists with that name but was not installed by this tool'));
  log(dim(`Data: ${tilde(dataHome())}`));
}

function cancelled() {
  log('cancelled');
  return 0;
}

function nothing(message) {
  log(message);
  return 0;
}
