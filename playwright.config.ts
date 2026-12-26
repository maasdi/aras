import { defineConfig } from '@playwright/test';

const PORT = 4173;
const IS_CI = Boolean(process.env.CI);

export default defineConfig({
  testDir: 'tests/e2e',
  timeout: IS_CI ? 1_200_000 : 240_000,
  expect: { timeout: IS_CI ? 60_000 : 20_000 },
  // GitHub has no graphics card and can need 25 seconds for one picture, so only one page at a time.
  workers: IS_CI ? 1 : 3,
  fullyParallel: true,
  retries: IS_CI ? 1 : 0,
  reporter: IS_CI ? [['list'], ['github']] : 'list',
  use: {
    screenshot: 'only-on-failure',
    baseURL: process.env.SITE_URL ?? `http://localhost:${PORT}`,
    contextOptions: { reducedMotion: 'reduce' },
    launchOptions: {
      args: [
        '--use-gl=angle',
        '--use-angle=swiftshader',
        '--enable-unsafe-swiftshader',
        '--ignore-gpu-blocklist',
      ],
    },
  },
  webServer: process.env.SITE_URL
    ? undefined
    : {
        command: `npm run build && npm run preview -- --port ${PORT} --strictPort`,
        port: PORT,
        reuseExistingServer: !IS_CI,
      },
});
