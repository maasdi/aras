import { COMPUTER, expect, test } from './support/home-page.ts';

test.use({ ...COMPUTER, contextOptions: { reducedMotion: 'no-preference' } });

test('picking a room walks there step by step', async ({ home, page }) => {
  await home.waitUntilStill();
  await home.press('walk-button');
  await page.waitForTimeout(700);
  const start = (await home.cameraPosition()).join();
  await home.press('room-dining');
  await expect.poll(async () => (await home.cameraPosition()).join()).not.toBe(start);
  await home.waitUntilStill();
  await expect(home.element('location')).toHaveText('Show Unit, Dining');
});
