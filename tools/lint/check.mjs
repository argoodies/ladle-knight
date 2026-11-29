// Lints index.html's script and fails only on problems that are new since a git ref (default HEAD), so the old
// file's leftovers don't drown out what a change has just brought in. Both sides are formatted first, so a problem is
// matched by its rule and the text of its line, not by where it is.
// usage: node tools/lint/check.mjs [ref=HEAD] [file=index.html] [--all]   (--all: list every problem, old ones too)
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { ESLint } from 'eslint';
import * as prettier from 'prettier';
import { splitHtml, PRETTIER } from './common.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url)), ROOT = path.resolve(HERE, '../..');
const args = process.argv.slice(2).filter(a => !a.startsWith('--')), all = process.argv.includes('--all');
const ref = args[0] || 'HEAD', file = args[1] || 'index.html';

const eslint = new ESLint({ cwd: HERE, overrideConfigFile: path.join(HERE, 'eslint.config.mjs') });
async function problems(html) {
  const { js, line0 } = splitHtml(html), src = await prettier.format(js, PRETTIER), lines = src.split('\n');
  const [r] = await eslint.lintText(src, { filePath: path.join(HERE, 'page.js') });
  return { list: r.messages.map(m => ({ ...m, text: (lines[(m.line || 1) - 1] || '').trim(), key: `${m.ruleId}|${m.message}|${(lines[(m.line || 1) - 1] || '').trim()}` })), formatted: src === js, line0 };
}

const now = await problems(fs.readFileSync(path.resolve(ROOT, file), 'utf8'));
let old = [];
try { old = (await problems(execFileSync('git', ['show', `${ref}:${file}`], { cwd: ROOT, encoding: 'utf8', maxBuffer: 1 << 28 }))).list; }
catch { console.log(`check: no ${file} at ${ref}, every problem counts as new`); }

const seen = new Map(); for (const m of old) seen.set(m.key, (seen.get(m.key) || 0) + 1);
const fresh = now.list.filter(m => { const n = seen.get(m.key) || 0; if (n > 0) { seen.set(m.key, n - 1); return false; } return true; });
const show = (m, tag) => console.log(`${tag} ${m.ruleId || 'parse'}: ${m.message}\n    ${m.text.slice(0, 160)}`);
if (all) for (const m of now.list) show(m, fresh.includes(m) ? 'NEW' : 'old');
if (!now.formatted) console.log('check: note: index.html is not formatted (node tools/lint/fmt.mjs)');
if (fresh.length) { if (!all) for (const m of fresh) show(m, 'NEW'); console.error(`check: ${fresh.length} new problem(s) since ${ref}`); process.exit(1); }
console.log(`check: ok, nothing new since ${ref} (${now.list.length} old problem(s) left)`);
