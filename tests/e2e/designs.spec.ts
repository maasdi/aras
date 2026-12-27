import { DESIGN_IDS } from '../../src/config/designs.ts';
import { COMPUTER, expect, test } from './support/home-page.ts';

test.use(COMPUTER);

const rounded = (position: number[]) => position.map((value) => value.toFixed(2)).join();

test('changing design while walking keeps you in place', async ({ home }) => {
  await home.press('walk-button');
  await home.waitUntilStill();
  const start = rounded(await home.cameraPosition());
  await home.press('room-dining');
  await expect.poll(async () => rounded(await home.cameraPosition())).not.toBe(start);
  await home.waitUntilStill();
  const position = rounded(await home.cameraPosition());
  await home.chooseDesign('walnut-cafe');
  await expect(home.element('location')).toContainText('Walnut Café');
  await expect(home.element('design-walnut-cafe')).toHaveAttribute('aria-current', 'true');
  expect(rounded(await home.cameraPosition())).toBe(position);
  await home.chooseDesign('show-unit');
  await expect(home.element('location')).toContainText('Show Unit');
});

test('the room card describes the chosen design', async ({ home, page }) => {
  await home.chooseDesign('walnut-cafe');
  await home.expectMode('overview');
  await home.press('room-kitchen');
  await expect(home.element('card-note')).toHaveText('Marble bar with two stools');
  await home.chooseDesign('show-unit');
  await expect(home.element('card-note')).toHaveText('Island, hob and garden window');
  await home.press('card-close');

  await home.press('design-button');
  await expect(home.element('design-panel')).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(home.element('design-panel')).toBeHidden();
  await home.press('design-button');
  await page.mouse.click(600, 450);
  await expect(home.element('design-panel')).toBeHidden();
  await home.expectMode('overview');
});

for (const design of DESIGN_IDS)
  test(`furniture can be taken out and put back in ${design}`, async ({ home, page }) => {
    if (design !== 'show-unit') await home.chooseDesign(design);
    await home.press('walk-button');
    const furnished = await home.visibleFurnitureCount();
    expect(furnished).toBeGreaterThan(0);

    const depthReachedInKitchen = async () => {
      await page.evaluate(() => window.walkthrough.standAt([650, 1370, 1.55], [650, 1480, 1.5]));
      await page.keyboard.down('w');
      await page.waitForTimeout(8000);
      await page.keyboard.up('w');
      return (await home.cameraPosition())[2];
    };
    const depthWithCabinets = await depthReachedInKitchen();

    await home.setFurniture(false);
    expect(await home.visibleFurnitureCount()).toBe(0);
    expect(await depthReachedInKitchen()).toBeGreaterThan(depthWithCabinets + 0.3);

    await home.setFurniture(true);
    expect(await home.visibleFurnitureCount()).toBe(furnished);
  });
