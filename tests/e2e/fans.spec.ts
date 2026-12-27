import type { FanId } from '../../src/types.ts';
import { COMPUTER, type HomePage, expect, test } from './support/home-page.ts';

test.use(COMPUTER);

const bladePlace = (home: HomePage, fan: FanId) =>
  home.page.evaluate((id) => {
    let place = '';
    window.walkthrough.scene.traverse((node) => {
      if (node.userData.fan === id && node.visible)
        place = node.matrixWorld.elements.map((value) => value.toFixed(3)).join();
    });
    return place;
  }, fan);

test('the fans turn only in the furnished Walnut Café', async ({ home, page }) => {
  await home.press('walk-button');
  await home.press('more-button');
  await expect(home.element('fans-switch')).toBeHidden();
  await home.chooseDesign('walnut-cafe');

  const isTurning = async (fan: FanId) => {
    const before = await bladePlace(home, fan);
    expect(before).not.toBe('');
    await page.waitForTimeout(700);
    return (await bladePlace(home, fan)) !== before;
  };
  expect(await isTurning('living')).toBe(false);
  await home.press('fans-switch');
  for (const [fan, x, y] of [
    ['living', 654, 980],
    ['master', 1130, 700],
    ['bed2', 960, 640],
  ] as const) {
    await page.evaluate(
      ([fromX, fromY]) =>
        window.walkthrough.standAt([fromX, fromY, 1.55], [fromX - 20, fromY - 200, 1.9]),
      [x, y] as const,
    );
    await expect.poll(() => isTurning(fan)).toBe(true);
  }
  await page.evaluate(() => window.walkthrough.standAt([1120, 1150, 1.55], [1246, 500, 2.4]));
  await page.waitForTimeout(1500);
  expect(await isTurning('master')).toBe(true);
  await home.press('fans-switch');
  await expect.poll(() => isTurning('master')).toBe(false);

  await home.setFurniture(false);
  await expect(home.element('fans-switch')).toBeHidden();
  expect(await bladePlace(home, 'living')).toBe('');
});
