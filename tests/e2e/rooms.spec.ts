import { ROOMS } from '../../src/config/rooms.ts';
import { COMPUTER, expect, test } from './support/home-page.ts';

test.use(COMPUTER);

test('every numbered dot on the plan opens its room', async ({ home, page }) => {
  await home.press('plan-button');
  await home.waitUntilStill();
  const coveredDots = await page.evaluate(() =>
    [...document.querySelectorAll('#room-dots > button')]
      .filter((dot) => {
        const { x, y } = dot.getBoundingClientRect();
        return !dot.contains(document.elementFromPoint(x + 22, y + 22));
      })
      .map((dot) => dot.id),
  );
  expect(coveredDots).toEqual([]);

  for (const { id, name } of ROOMS) {
    await home.press(`dot-${id}`);
    await expect(home.element('card-name')).toHaveText(name);
    await expect(home.element('location')).toHaveText(`Show Unit, ${name}`);
    await page.keyboard.press('Escape');
    await home.expectMode('plan');
  }
});

test('a room card can be turned, entered and left', async ({ home, page }) => {
  await home.press('room-kitchen');
  await expect(home.element('card')).toBeVisible();
  await page.waitForTimeout(900);
  const heading = await home.element('compass-degrees').textContent();
  expect(heading).toBeTruthy();
  const view = (await home.element('view').boundingBox()) ?? { x: 0, y: 0 };
  await page.mouse.move(view.x + 300, view.y + 200);
  await page.mouse.down();
  await page.mouse.move(view.x + 480, view.y + 210, { steps: 4 });
  await page.mouse.up();
  await expect(home.element('compass-degrees')).not.toHaveText(String(heading));

  await home.press('walk-from-card');
  await expect(home.element('card')).toBeHidden();
  await home.expectMode('walk');
  await home.press('overview-button');
  await home.waitUntilStill();
  await home.expectMode('overview');

  await home.press('room-master');
  await expect(home.element('card-name')).toHaveText('Main bedroom');
  await home.press('card-close');
  await home.expectMode('overview');
});

test('the About page opens and closes', async ({ home, page }) => {
  await home.press('about-button');
  await expect(home.element('about-dialog')).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(home.element('about-dialog')).toBeHidden();
});
