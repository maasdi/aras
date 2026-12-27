import type { BrowserContext, Page } from '@playwright/test';
import { HomePage, PHONE, expect, test as base } from './support/home-page.ts';

const test = base.extend<{ home: HomePage }>({
  home: async ({ page }, use) => use(new HomePage(page)),
});
test.use(PHONE);

const SAVING_TIMEOUT = 600_000;

const isSiteFile = (url: string) => /\/(assets|app)\//.test(url);

function recordDownloads(context: BrowserContext) {
  const urls: string[] = [];
  context.on('response', (response) => {
    if (isSiteFile(response.url()) && !response.fromServiceWorker()) urls.push(response.url());
  });
  return urls;
}

const savedFiles = (page: Page) =>
  page.evaluate(async () => {
    const files = await caches.open('files');
    return (await files.keys()).map(({ url }) => url);
  });

const isSaved = async (page: Page, file: string) =>
  (await savedFiles(page)).some((url) => url.includes(file));

async function waitUntilSaved(page: Page) {
  await expect
    .poll(async () => (await savedFiles(page)).filter((url) => url.includes('/empty-')).length, {
      timeout: SAVING_TIMEOUT,
    })
    .toBe(6);
  for (const file of ['weave.webp', 'walnut-cafe/movie.webp', 'walnut-cafe/scene.json'])
    await expect.poll(() => isSaved(page, file), { timeout: SAVING_TIMEOUT }).toBe(true);
}

const publish = (context: BrowserContext, version: string) =>
  context.route(/\/(\?.*)?$/, async (route) => {
    const response = await route.fetch();
    const page = await response.text();
    const body = page.replace(/(name="version" content=")[^"]*/, `$1${version}`);
    await route.fulfill({ response, body });
  });

const shownVersion = (page: Page) => page.locator('meta[name="version"]').getAttribute('content');

test('a second visit downloads nothing again but always gets the newest page', async ({
  home,
  page,
  context,
}) => {
  await home.open();
  await waitUntilSaved(page);
  const downloads = recordDownloads(context);

  await publish(context, 'next-version');
  await home.open();
  expect(await shownVersion(page)).toBe('next-version');
  await home.chooseDesign('walnut-cafe');
  expect(downloads).toEqual([]);
});

test('data saver keeps only the files already used', async ({ home, page }) => {
  await page.addInitScript(() =>
    Object.defineProperty(navigator, 'connection', { value: { saveData: true } }),
  );
  const requests: string[] = [];
  page.on('request', (request) => requests.push(request.url()));
  await home.open();
  await expect.poll(() => isSaved(page, 'weave.webp'), { timeout: SAVING_TIMEOUT }).toBe(true);
  await page.waitForTimeout(3000);
  expect(requests.filter((url) => url.includes('walnut-cafe'))).toEqual([]);
});

test('the view by day arrives after the home has opened', async ({ home, page }) => {
  let releaseDayView = () => {};
  const dayViewMayArrive = new Promise<void>((resolve) => (releaseDayView = resolve));
  await page.route(/surroundings\/day/, async (route) => {
    await dayViewMayArrive;
    await route.continue();
  });
  await home.open();
  const arrived = page.waitForResponse(/surroundings\/day/);
  releaseDayView();
  expect((await arrived).ok()).toBe(true);
});

test('files of an older version are removed', async ({ home, page }) => {
  await home.open();
  await waitUntilSaved(page);
  await page.evaluate(async () => {
    const files = await caches.open('files');
    await files.put('assets/bathroom/home.glb?v=outdated', new Response('old'));
  });
  await home.open();
  await expect
    .poll(async () => (await savedFiles(page)).some((url) => url.endsWith('outdated')))
    .toBe(false);
});

test('an open page offers a new version', async ({ home, page, context }) => {
  await page.clock.install();
  await home.open();
  await expect(home.element('new-version')).toBeHidden();
  await publish(context, 'next-version');
  await page.clock.fastForward('11:00');
  await expect(home.element('new-version')).toBeVisible();
  await home.press('new-version');
  await expect.poll(() => shownVersion(page)).toBe('next-version');
});
