import { defineConfig } from 'vitest/config';
import { assetManifest } from './scripts/asset-manifest.ts';

export default defineConfig({
  base: './',
  plugins: [assetManifest()],
  build: { assetsDir: 'app', target: 'es2022', chunkSizeWarningLimit: 1000 },
  test: { include: ['tests/unit/**/*.test.ts'] },
});
