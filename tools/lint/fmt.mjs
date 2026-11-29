// Formats the <script> in index.html with Prettier (one statement per line, so a trailing // comment can only ever
// cover its own statement), and proves nothing changed but layout: the code's syntax tree, and every comment's text,
// must be the same before and after, or the file is left alone.
// usage: node tools/lint/fmt.mjs [file=index.html] [--check]
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import * as prettier from 'prettier';
import * as espree from 'espree';
import { splitHtml, PRETTIER } from './common.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const file = path.resolve(ROOT, process.argv.slice(2).find(a => !a.startsWith('--')) || 'index.html');
const check = process.argv.includes('--check');

const html = fs.readFileSync(file, 'utf8');
const { head, js, tail } = splitHtml(html);
const out = await prettier.format(js, PRETTIER);

const tree = src => {
  const comments = [];
  const ast = espree.parse(src, { ecmaVersion: 'latest', sourceType: 'script', comment: true, onComment: comments });
  const flat = (n, op) => (n.type === 'LogicalExpression' && n.operator === op ? [...flat(n.left, op), ...flat(n.right, op)] : [n]);
  const strip = n => {
    if (Array.isArray(n)) return n.map(strip);
    if (!n || typeof n !== 'object') return n;
    if (n.type === 'LogicalExpression') return { type: 'Logical', op: n.operator, items: flat(n, n.operator).map(strip) };      // a || (b || c) and (a || b) || c run alike: Prettier may drop the brackets
    const o = {};
    for (const k of Object.keys(n)) if (!['start', 'end', 'loc', 'range', 'raw', 'comments'].includes(k)) o[k] = strip(n[k]);
    if (n.type === 'Literal' && typeof n.value === 'string') o.value = n.value;
    if (n.type === 'TemplateElement') o.value = { cooked: n.value.cooked };
    return o;
  };
  return { ast: JSON.stringify(strip(ast)), comments: comments.map(c => c.type + ':' + c.value.trim().replace(/\s+/g, ' ')) };
};
const a = tree(js), b = tree(out);
if (a.ast !== b.ast) { console.error('fmt: the formatted code differs from the original, not written'); process.exit(2); }
if (a.comments.join('\n') !== b.comments.join('\n')) { console.error('fmt: comments changed, not written'); process.exit(2); }

if (check) {
  if (out !== js) { console.error(`fmt: ${path.relative(ROOT, file)} is not formatted (run node tools/lint/fmt.mjs)`); process.exit(1); }
  console.log('fmt: ok');
} else if (out !== js) {
  fs.writeFileSync(file, head + out + tail);
  console.log(`fmt: formatted ${path.relative(ROOT, file)}: ${js.split('\n').length} -> ${out.split('\n').length} lines (same code, same comments)`);
} else console.log('fmt: already formatted');
