import { COMPUTER, expect, test } from './support/home-page.ts';

test.use(COMPUTER);

const distanceBetween = (from: number[], to: number[]) =>
  Math.hypot(from[0] - to[0], from[2] - to[2]);

test('keys, room list and small map work while walking', async ({ home, page }) => {
  await home.press('walk-button');
  await page.waitForTimeout(700);
  const start = await home.cameraPosition();
  await page.keyboard.down('w');
  await expect
    .poll(async () => distanceBetween(start, await home.cameraPosition()))
    .toBeGreaterThan(0.1);
  await page.keyboard.up('w');

  await home.press('map-switch');
  await expect(page.locator('#mini-map svg')).toBeVisible();
  await home.press('room-kitchen');
  await home.waitUntilStill();
  await expect(home.element('location')).toHaveText('Show Unit, Kitchen');

  await home.press('walk-button');
  await home.waitUntilStill();
  await home.expectMode('plan');
});
