import js from '@eslint/js';
import { defineConfig, globalIgnores } from 'eslint/config';
import prettier from 'eslint-config-prettier';
import importPlugin from 'eslint-plugin-import-x';
import typescript from 'typescript-eslint';

export default defineConfig([
  globalIgnores(['dist', 'model', 'test-results', 'playwright-report']),
  js.configs.recommended,
  typescript.configs.recommended,
  {
    plugins: { import: importPlugin },
    rules: {
      eqeqeq: 'error',
      '@typescript-eslint/consistent-type-imports': 'error',
      'import/no-cycle': 'error',
      'import/order': ['error', { alphabetize: { order: 'asc' } }],
    },
  },
  prettier,
]);
