// Checks for index.html's script (run through check.mjs, which lints the script on its own).
// Above all sonarjs/no-commented-code: code that has ended up inside a comment, as when a // comment is added
// mid-line and swallows the statements after it. The rest catch the usual slips.
import sonarjs from 'eslint-plugin-sonarjs';
import globals from 'globals';
import ramen from './swallowed.mjs';

export default [
  {
    files: ['**/*.js'],
    languageOptions: {
      ecmaVersion: 'latest',
      sourceType: 'script',
      globals: { ...globals.browser },
    },
    plugins: { sonarjs, ramen },
    rules: {
      'ramen/no-swallowed-code': 'error',
      'sonarjs/no-commented-code': 'error',
      'no-undef': 'error',
      'no-unreachable': 'error',
      'no-dupe-keys': 'error',
      'no-dupe-args': 'error',
      'no-duplicate-case': 'error',
      'no-redeclare': 'error',
      'no-const-assign': 'error',
      'no-func-assign': 'error',
      'no-self-assign': 'error',
      'no-self-compare': 'error',
      'no-unsafe-negation': 'error',
      'no-unused-expressions': ['error', { allowShortCircuit: true, allowTernary: true }],
      'use-isnan': 'error',
      'valid-typeof': 'error',
    },
  },
];
