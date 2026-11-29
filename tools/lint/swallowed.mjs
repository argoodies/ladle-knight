// ESLint rule: code that has ended up at the end of a // comment. It happens when a comment is added in the middle
// of a line and everything after it on that line, real statements, turns into comment (MELO 2026-11-29: twice in a
// day, once the selling box never emptied, once the candlestick bubbles never came). sonarjs/no-commented-code only
// looks at whole comments, and these start as prose, so this looks for a tail of the comment that parses as code.
import * as espree from 'espree';

const CODEY = new Set(['CallExpression', 'AssignmentExpression', 'UpdateExpression', 'IfStatement', 'VariableDeclaration', 'ReturnStatement', 'ForStatement', 'ForOfStatement', 'ForInStatement', 'WhileStatement', 'FunctionDeclaration']);
function codey(node) {
  let hit = false;
  (function walk(n) {
    if (hit || !n || typeof n !== 'object') return;
    if (Array.isArray(n)) return n.forEach(walk);
    if (CODEY.has(n.type)) { hit = true; return; }
    for (const k in n) if (k !== 'parent' && k !== 'loc' && k !== 'range') walk(n[k]);
  })(node);
  return hit;
}
export function swallowedTail(text) {      // the swallowed code may itself have had a // comment after it, so each stretch between two // is tried
  for (const seg of text.split('//')) { const tail = tailOf(seg.replace(/\/\*.*?\*\//g, ' ')); if (tail) return tail; }
  return null;
}
function tailOf(text) {
  const t = text.trimEnd();
  if (!/[;}]$/.test(t)) return null;      // swallowed statements end as statements do
  for (let i = 0; i < t.length; i++) {
    if (i > 0 && t[i - 1] !== ' ') continue;
    const tail = t.slice(i);
    if (!/^[A-Za-z_$({[!]/.test(tail) || !/[;=(]/.test(tail)) continue;
    let ast; try { ast = espree.parse(tail, { ecmaVersion: 'latest', sourceType: 'script' }); } catch { continue; }
    if (ast.body.length && codey(ast)) return tail;
  }
  return null;
}

export default {
  rules: {
    'no-swallowed-code': {
      meta: { type: 'problem', messages: { swallowed: 'Code inside a // comment: "{{tail}}"' } },
      create(context) {
        return {
          Program() {
            for (const c of context.sourceCode.getAllComments()) {
              if (c.type !== 'Line') continue;
              const tail = swallowedTail(c.value);
              if (tail) context.report({ loc: c.loc, messageId: 'swallowed', data: { tail: tail.slice(0, 80) } });
            }
          },
        };
      },
    },
  },
};
