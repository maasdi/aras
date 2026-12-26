import { COMPUTER, PHONE, type ScreenPoint, expect, test } from './support/home-page.ts';

const metresIn = (notice: string | null) => Number.parseFloat((notice ?? '').replace('About ', ''));

for (const [device, options] of Object.entries({ computer: COMPUTER, phone: PHONE }))
  test.describe(device, () => {
    test.use(options);

    test('distances can be measured on the plan and inside', async ({ home, page }) => {
      const notice = home.element('notice');
      const { width, height } = options.viewport;
      const measure = async (from: ScreenPoint, to: ScreenPoint) => {
        await home.tapScreen(...from);
        await expect(notice).toHaveText('Now tap the second point');
        await home.tapScreen(...to);
        await expect(notice).toHaveText(/^About/);
        return metresIn(await notice.textContent());
      };

      await home.press('plan-button');
      await home.waitUntilStill();
      await home.press('measure-button');
      await expect(notice).toHaveText('Tap the first point');
      const corner = await home.screenPositionOf(1, -7);
      const threeMetresAcross = await home.screenPositionOf(4, -7);
      const threeMetresDown = await home.screenPositionOf(1, -4);
      expect(Math.abs((await measure(corner, threeMetresAcross)) - 3)).toBeLessThan(0.06);
      expect(Math.abs((await measure(corner, threeMetresDown)) - 3)).toBeLessThan(0.06);
      await home.expectMode('plan');
      await home.press('stop-measuring');
      await expect(notice).toBeHidden();

      await home.press('walk-button');
      await page.waitForTimeout(1500);
      await home.press('measure-button');
      const position = (await home.cameraPosition()).join();
      await measure([width * 0.72, height * 0.42], [width * 0.86, height * 0.55]);
      expect((await home.cameraPosition()).join()).toBe(position);
      await home.press('stop-measuring');
      await home.tapScreen(width * 0.5, height * 0.62);
      await expect.poll(async () => (await home.cameraPosition()).join()).not.toBe(position);
    });
  });
