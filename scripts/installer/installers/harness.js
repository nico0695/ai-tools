import { existsSync } from 'node:fs';
import path from 'node:path';
import { REPO } from '../core/context.js';

const ROOT = path.join(REPO, 'harness', 'stable');
const SDD = path.join(ROOT, 'sdd-lite');
const TL = path.join(ROOT, 'task-ledger');
const DOSSIER = path.join(ROOT, 'dossier');
const PRESERVE = ['project-context.md', 'skill-catalog.md', 'openspec'];

/** @type {(import('../types.js').Item & { src: string, skills: string[], next: string[], nextIfUpToDate?: boolean })[]} */
const HARNESSES = [
  {
    id: 'sdd-lite',
    default: true,
    scopes: ['project'],
    description: 'Structured workflow for bounded repo changes',
    src: SDD,
    skills: ['sddl-init'],
    next: ['Next: run sddl-init in your agent to finish project setup', '  skill: sdd-lite/skills/sddl-init/SKILL.md'],
  },
  {
    id: 'task-ledger',
    scopes: ['project'],
    description: 'Local task files: capture, formalize, resume, close; read-only impact analysis',
    src: TL,
    skills: ['tl-task', 'tl-impact'],
    next: ['Next (task-ledger): ask your agent to run "tl-task init" to create the registry'],
  },
  {
    id: 'dossier',
    scopes: ['project', 'user'],
    existing: 'unmanaged',
    allowUninstall: false,
    together: true,
    description: 'Analyses, reviews and releases kept outside the repo; per project or for your user',
    src: DOSSIER,
    skills: ['dossier', 'dossier-search'],
    next: ['Next (dossier): in each clone, ask your agent to run "dossier init" to connect it to its data'],
    nextIfUpToDate: true,
  },
];

const find = (id) => HARNESSES.find((h) => h.id === id);

function skillUnits(item, ctx) {
  const { src, skills } = find(item.id);
  return ctx.providers.flatMap((provider) => skills.map((name) => ({
    item: item.id,
    provider,
    kind: 'dir',
    src: path.join(src, 'skills', name),
    dest: path.join(ctx.providerDir(provider), 'skills', name),
  })));
}

/** @type {import('../types.js').Installer} */
export default {
  id: 'harness',
  label: 'Harness',
  scopes: ['project', 'user'],
  defaultScope: 'project',
  providers: ['claude', 'agents'],
  allowEmptyProviders: true,
  allowSelf: false,
  allowUninstall: false,
  existing: 'update',
  groups: [{ id: 'stable', default: true }],
  items: () => HARNESSES.map((h) => {
    if (!h.skills.every((name) => existsSync(path.join(h.src, 'skills', name, 'SKILL.md')))) {
      throw new Error(`${h.id} package not found in ${h.src}`);
    }
    const { id, scopes, existing, allowUninstall, together, description } = h;
    return { id, group: 'stable', scopes, existing, allowUninstall, together, description, ...(h.default && { default: true }) };
  }),
  units: (item, ctx) => [
    ...(item.id === 'sdd-lite'
      ? [{ item: item.id, kind: 'sync-dir', src: SDD, dest: path.join(ctx.base, 'sdd-lite'), preserve: PRESERVE }]
      : []),
    ...skillUnits(item, ctx),
  ],
  nextSteps: (ctx, items, { upToDate = false } = {}) =>
    items.map((item) => find(item.id)).filter((h) => !upToDate || h.nextIfUpToDate).flatMap((h) => h.next),
};
