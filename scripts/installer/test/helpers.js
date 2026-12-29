import { mkdirSync, mkdtempSync, readdirSync, realpathSync, rmSync, writeFileSync } from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { after } from 'node:test';

export function tempDir() {
  const dir = mkdtempSync(path.join(os.tmpdir(), 'ai-tools-test-'));
  after(() => rmSync(dir, { recursive: true, force: true }));
  return dir;
}

export function writeTree(root, files) {
  for (const [rel, content] of Object.entries(files)) {
    mkdirSync(path.dirname(path.join(root, rel)), { recursive: true });
    writeFileSync(path.join(root, rel), content);
  }
  return root;
}

// Links are listed, not followed.
export function listFiles(root, rel = '') {
  return readdirSync(path.join(root, rel), { withFileTypes: true })
    .flatMap((e) => (e.isDirectory() ? listFiles(root, `${rel}${e.name}/`) : [`${rel}${e.name}`]))
    .sort();
}

// Temporary installer data and home folder, so that no test reaches the real ones.
export function isolate(t) {
  const home = realpathSync(tempDir());
  const env = { AI_TOOLS_HOME: path.join(realpathSync(tempDir()), 'data'), HOME: home, USERPROFILE: home };
  const saved = Object.fromEntries(Object.keys(env).map((key) => [key, process.env[key]]));
  Object.assign(process.env, env);
  t.after(() => {
    for (const [key, value] of Object.entries(saved)) {
      if (value === undefined) delete process.env[key];
      else process.env[key] = value;
    }
  });
  return home;
}

// Replaces stdout for the installer, whose output is text. The test runner reports through the same stream, in buffers.
export function captureOutput(t, onText) {
  const { stdout } = process;
  const write = stdout.write.bind(stdout);
  t.mock.method(stdout, 'write', (chunk, ...rest) => {
    if (typeof chunk !== 'string') return write(chunk, ...rest);
    onText(chunk);
    return true;
  });
}

// A terminal that answers each menu with the next list of keys. Returns the menus shown and the whole output.
export function terminal(t, answers) {
  const { stdin, stdout } = process;
  const saved = [stdin, stdout].map((s) => [s, Object.getOwnPropertyDescriptor(s, 'isTTY')]);
  const { setRawMode } = stdin;
  const color = process.env.NO_COLOR;
  saved.forEach(([s]) => Object.defineProperty(s, 'isTTY', { value: true, configurable: true }));
  stdin.setRawMode = () => stdin;
  process.env.NO_COLOR = '1';
  const pending = [...answers];
  const seen = { menus: [], output: '' };
  captureOutput(t, (text) => {
    seen.output += text;
    if (text.startsWith('\x1b[0J')) {
      seen.menus.push(text.slice('\x1b[0J'.length));
      const keys = pending.shift() ?? ['escape'];
      setImmediate(() => keys.forEach((name) => stdin.emit('keypress', '', { name })));
    }
  });
  t.after(() => {
    saved.forEach(([s, own]) => (own ? Object.defineProperty(s, 'isTTY', own) : delete s.isTTY));
    stdin.setRawMode = setRawMode;
    if (color === undefined) delete process.env.NO_COLOR;
    else process.env.NO_COLOR = color;
  });
  return seen;
}
