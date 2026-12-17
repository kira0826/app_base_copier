import { defineConfig } from 'vitest/config';
import react from '@vitejs/plugin-react';
import utils from './vite/utils.ts';
import environment from './vite/environment.ts';

utils.mergeI18nJson();

export default defineConfig({
  plugins: [react()],
  define: {
    'process.env.LOG_LEVEL': JSON.stringify('info'),
    I18N_HASH: JSON.stringify('generated_hash'),
    DEVELOPMENT: false,
    VERSION: JSON.stringify(environment.VERSION),
    SERVER_API_URL: JSON.stringify(environment.SERVER_API_URL),
  },
  resolve: {
    alias: {
      path: 'path-browserify',
      sinon: utils.root('node_modules/sinon/pkg/sinon-esm.js'),
      ...utils.mapTypescriptAliasToViteAlias(),
      ...Object.fromEntries(['fs', 'url', 'source-map-js'].map(m => [m, utils.root('vite/shims/empty.ts')])),
    },
  },
  test: {
    globals: true,
    environment: 'jsdom',
    setupFiles: ['./frontend/app/setup-tests.ts'],
    include: ['frontend/app/**/*.spec.{ts,tsx}'],
    coverage: {
      provider: 'v8',
      reporter: ['text', 'json', 'lcov'],
      reportsDirectory: './build/test-results/',
      exclude: ['frontend/app/**/*.spec.{ts,tsx}', 'frontend/app/setup-tests.ts', 'frontend/app/typings.d.ts'],
    },
    reporters: ['default', 'junit'],
    outputFile: {
      junit: './build/test-results/TESTS-results-vitest.xml',
    },
  },
});
