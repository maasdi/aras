import { COMPUTER, expect, test } from './support/home-page.ts';

test.use(COMPUTER);

test('the time slider and lamps change the light', async ({ home, page }) => {
  const exposure = () => page.evaluate(() => window.walkthrough.renderer.toneMappingExposure);
  await home.reveal('time-slider');
  for (const [hour, clock] of [
    [8, '8:00 AM'],
    [12, '12:00 PM'],
    [20, '8:00 PM'],
    [22, '10:00 PM'],
  ] as const) {
    await home.element('time-slider').fill(String(hour));
    await expect(home.element('clock')).toHaveText(clock);
  }
  const withLamps = await exposure();
  await home.press('lamps-switch');
  await expect(home.element('lamps-switch')).toHaveAttribute('aria-pressed', 'false');
  expect(await exposure()).toBeGreaterThan(withLamps);
  await home.press('lamps-switch');
  await expect(home.element('lamps-switch')).toHaveAttribute('aria-pressed', 'true');
});
