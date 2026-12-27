import type { DoorId } from '../../src/types.ts';
import { COMPUTER, type HomePage, expect, test } from './support/home-page.ts';

test.use(COMPUTER);

const isPressed = (home: HomePage) => home.element('doors-switch').getAttribute('aria-pressed');

const doorPlace = (home: HomePage, door: DoorId) =>
  home.page.evaluate((id) => {
    let place = '';
    window.walkthrough.scene.traverse((node) => {
      if (node.userData.door === id && node.userData.name === 'door')
        place = node.matrixWorld.elements.map((value) => value.toFixed(2)).join();
    });
    return place;
  }, door);

test('tapping a door closes it and tapping again opens it', async ({ home, page }) => {
  await home.press('walk-button');
  const open = await doorPlace(home, 'master');
  await page.evaluate(() => window.walkthrough.standAt([1300, 772, 1.55], [1080, 880, 1.3]));
  await home.tapScreen(450, 310);
  await expect.poll(() => doorPlace(home, 'master')).not.toBe(open);
  expect(await isPressed(home)).toBe('false');

  await page.evaluate(() => window.walkthrough.standAt([1300, 772, 1.55], [1080, 772, 1.3]));
  await home.tapScreen(450, 310);
  await expect.poll(() => doorPlace(home, 'master')).toBe(open);
  expect(await isPressed(home)).toBe('true');
});

test('one button closes every door and a new design keeps them closed', async ({ home }) => {
  await home.press('walk-button');
  const open = await doorPlace(home, 'bed2');
  await home.press('doors-switch');
  await expect.poll(() => doorPlace(home, 'bed2')).not.toBe(open);
  const closed = await doorPlace(home, 'bed2');
  await home.chooseDesign('walnut-cafe');
  expect(await doorPlace(home, 'bed2')).toBe(closed);
  await home.press('doors-switch');
  await expect.poll(() => doorPlace(home, 'bed2')).toBe(open);
});

test('a closed door opens for someone who walks into it', async ({ home, page }) => {
  await home.press('walk-button');
  const open = await doorPlace(home, 'master');
  await home.press('doors-switch');
  await expect.poll(() => doorPlace(home, 'master')).not.toBe(open);
  await page.evaluate(() => window.walkthrough.standAt([985, 772, 1.55], [1200, 772, 1.5]));
  await page.keyboard.down('w');
  await expect
    .poll(async () => (await home.cameraPosition())[0], { timeout: 120_000 })
    .toBeGreaterThan(6.8);
  await page.keyboard.up('w');
  expect(await doorPlace(home, 'master')).toBe(open);
});
