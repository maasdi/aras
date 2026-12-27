import { defineConfig } from 'vitest/config';
import { assetManifest } from './scripts/asset-manifest.ts';
import { pageVersion } from './scripts/page-version.ts';

const SERVICE_WORKER = 'service-worker';

export default defineConfig({
  base: './',
  plugins: [assetManifest(), pageVersion()],
  build: {
    assetsDir: 'app',
    target: 'es2022',
    chunkSizeWarningLimit: 1000,
    rolldownOptions: {
      input: { index: 'index.html', [SERVICE_WORKER]: 'src/updates/service-worker.ts' },
      output: {
        entryFileNames: ({ name }) =>
          name === SERVICE_WORKER ? '[name].js' : 'app/[name]-[hash].js',
      },
    },
  },
  test: { include: ['tests/unit/**/*.test.ts'] },
});
