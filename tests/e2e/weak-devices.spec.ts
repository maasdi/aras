import { HomePage, PHONE, expect, test as base } from './support/home-page.ts';

const LARGEST_WORKING_TEXTURE = 1100;

declare global {
  interface Window {
    droppedPictures: number;
  }
}

const test = base.extend<{ home: HomePage }>({
  home: async ({ page }, use) => use(new HomePage(page)),
});
test.use(PHONE);

test('large pictures the phone drops are replaced by smaller ones', async ({ home, page }) => {
  await page.addInitScript((largest) => {
    window.droppedPictures = 0;
    for (const upload of ['texSubImage2D', 'texImage2D'] as const) {
      const original = WebGL2RenderingContext.prototype[upload] as (...args: unknown[]) => void;
      WebGL2RenderingContext.prototype[upload] = function (...args: unknown[]) {
        const picture = args.at(-1) as { width?: number } | null;
        const isTooLarge = (picture?.width ?? 0) >= largest && !ArrayBuffer.isView(picture);
        if (isTooLarge) window.droppedPictures++;
        else original.apply(this, args);
      };
    }
  }, LARGEST_WORKING_TEXTURE);
  await home.open();
  await home.press('walk-button');
  await home.chooseDesign('walnut-cafe');
  await home.chooseDesign('show-unit');
  await home.setFurniture(false);
  expect(await page.evaluate(() => window.droppedPictures)).toBeGreaterThan(0);

  const brightness = await page.evaluate(() => {
    const { draw, renderer } = window.walkthrough;
    draw();
    const copy = document.createElement('canvas');
    copy.width = copy.height = 32;
    const context = copy.getContext('2d');
    if (!context) return 0;
    context.drawImage(renderer.domElement, 0, 0, 32, 32);
    const { data } = context.getImageData(0, 0, 32, 32);
    return data.reduce((sum, value, i) => sum + (i % 4 < 3 ? value : 0), 0) / (32 * 32 * 3);
  });
  expect(brightness).toBeGreaterThan(40);
  expect(home.errors).toEqual([]);
});

test('a broken first load retries once by itself', async ({ home, page }) => {
  let isFirstVisit = true;
  await page.route(/\/app\/.*\.js$/, (route) => {
    if (!isFirstVisit) return route.continue();
    isFirstVisit = false;
    return route.fulfill({ body: 'null.x', contentType: 'text/javascript' });
  });
  await home.open();
  expect(isFirstVisit).toBe(false);
  await expect(home.element('loading')).toHaveClass(/done/);
  expect(page.url()).not.toContain('again=');
});

test('a phone without 3D support gets help instead of a black page', async ({ home, page }) => {
  await page.addInitScript(() => {
    HTMLCanvasElement.prototype.getContext = (() =>
      null) as typeof HTMLCanvasElement.prototype.getContext;
  });
  await page.goto('./');
  await expect(home.element('loading-retry')).toBeVisible({ timeout: 40_000 });
  await expect(home.element('loading-step')).toContainText('taking too long');
});
