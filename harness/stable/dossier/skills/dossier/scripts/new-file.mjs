// Creates one file only if nothing is there. The content comes from standard input.
// It never creates folders, replaces, deletes or edits.
// Usage: node new-file.mjs <absolute path>

import { closeSync, openSync, writeFileSync } from 'node:fs';
import path from 'node:path';

const EXIT = { created: 0, exists: 2, error: 1 };
const REASONS = { ENOENT: 'missing-folder', ENOTDIR: 'missing-folder', EACCES: 'not-writable', EPERM: 'not-writable', EROFS: 'not-writable' };

function answer(result, rest) {
  process.stdout.write(`${JSON.stringify({ result, ...rest })}\n`);
  process.exitCode = EXIT[result];
}

async function readInput() {
  if (process.stdin.isTTY) return Buffer.alloc(0);
  const chunks = [];
  for await (const chunk of process.stdin) chunks.push(chunk);
  return Buffer.concat(chunks);
}

async function main(args) {
  if (args.length !== 1) return answer('error', { reason: 'usage' });
  const [file] = args;
  if (!path.isAbsolute(file)) return answer('error', { reason: 'relative-path', path: file });
  const content = await readInput();
  if (content.length === 0) return answer('error', { reason: 'empty-content', path: file });

  let descriptor;
  try {
    descriptor = openSync(file, 'wx');
    writeFileSync(descriptor, content);
    closeSync(descriptor);
  } catch (error) {
    if (descriptor === undefined && error.code === 'EEXIST') return answer('exists', { path: file });
    // After the file was opened it is new and possibly incomplete: it is reported, not removed.
    const rest = { reason: REASONS[error.code] ?? error.code ?? 'unknown', path: file };
    return answer('error', descriptor === undefined ? rest : { ...rest, partial: true });
  }
  return answer('created', { path: file });
}

await main(process.argv.slice(2));
