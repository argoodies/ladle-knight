// Shared by fmt.mjs and check.mjs: where index.html's one <script> is, and how it is formatted.
export const PRETTIER = { parser: 'babel', printWidth: 120, singleQuote: true, trailingComma: 'all', arrowParens: 'avoid' };

export function splitHtml(html) {
  const a = html.indexOf('<script>'), b = html.lastIndexOf('</script>');
  if (a < 0 || b < a) throw new Error('no <script> in the page');
  const s = a + '<script>'.length;
  return { head: html.slice(0, s) + '\n', js: html.slice(s, b).replace(/^\n/, ''), tail: html.slice(b), line0: html.slice(0, s).split('\n').length };
}
