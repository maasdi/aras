import { PHONE, SIDEWAYS_PHONE, SMALL_PHONE, expect, test } from './support/home-page.ts';

const SMALLEST_BUTTON = 43.5;

function findLayoutProblems(smallestButton: number) {
  const boxOf = (element: Element | null) => {
    if (!element) return null;
    const box = element.getBoundingClientRect();
    return box.width && getComputedStyle(element).visibility !== 'hidden' ? box : null;
  };
  const problems: string[] = [];
  if (document.documentElement.scrollWidth > innerWidth) problems.push('page scrolls sideways');
  const checked = 'header *,footer *,#card,#card *,#messages *,#mini-map,#joystick';
  for (const element of document.querySelectorAll(checked)) {
    const box = boxOf(element);
    if (!box) continue;
    const name = element.id || element.tagName;
    const isOffScreen =
      box.right > innerWidth + 1 || box.left < -1 || box.bottom > innerHeight + 1 || box.top < -1;
    if (isOffScreen) problems.push(`${name} is off screen`);
    if (element.tagName !== 'BUTTON') continue;
    if (element.scrollWidth > element.clientWidth + 1) problems.push(`${name} is cut off`);
    if (Math.min(box.width, box.height) < smallestButton) problems.push(`${name} is too small`);
  }
  const blocks = ['walk-button', 'dock', 'mini-map', 'joystick', 'notice', 'card', 'hint'].flatMap(
    (id) => {
      const box = boxOf(document.getElementById(id));
      return box ? [{ id, box }] : [];
    },
  );
  blocks.forEach((first, index) => {
    for (const second of blocks.slice(0, index)) {
      const overlaps =
        first.box.left < second.box.right - 1 &&
        first.box.right > second.box.left + 1 &&
        first.box.top < second.box.bottom - 1 &&
        first.box.bottom > second.box.top + 1;
      if (overlaps) problems.push(`${first.id} covers ${second.id}`);
    }
  });
  return problems;
}

for (const [device, options] of Object.entries({ phone: PHONE, 'small phone': SMALL_PHONE }))
  test.describe(device, () => {
    test.use(options);

    test('every screen fits', async ({ home, page }) => {
      const expectFit = async (screen: string) => {
        await page.waitForTimeout(400);
        expect(await page.evaluate(findLayoutProblems, SMALLEST_BUTTON), screen).toEqual([]);
      };
      await expectFit('overview');
      for (const button of ['design-button', 'rooms-button', 'light-button', 'more-button']) {
        await home.press(button);
        await expectFit(button);
      }
      await home.press('plan-button');
      await home.waitUntilStill();
      await expectFit('plan');
      await home.press('dot-bath2');
      await expectFit('room card');
      await home.chooseDesign('walnut-cafe');
      await home.press('room-kitchen');
      await expect(home.element('card-name')).toHaveText('Kitchen');
      await expectFit('Walnut Café room card');
      await home.press('walk-from-card');
      await expectFit('walking');
      await home.press('map-switch');
      await page.evaluate(() => {
        const notice = document.getElementById('notice');
        if (!notice) return;
        notice.hidden = false;
        notice.textContent = 'Setting up Walnut Café, 50%';
      });
      await expectFit('walking with map and notice');
    });
  });

test.describe('phone held sideways', () => {
  test.use(SIDEWAYS_PHONE);

  test('every menu fits without scrolling', async ({ home }) => {
    await home.chooseDesign('walnut-cafe');
    await home.press('walk-button');
    for (const menu of ['design', 'rooms', 'light', 'more']) {
      await home.press(`${menu}-button`);
      const panel = home.element(`${menu}-panel`);
      await expect(panel).toBeVisible();
      const hiddenHeight = await panel.evaluate((box) => box.scrollHeight - box.clientHeight);
      expect(hiddenHeight, menu).toBe(0);
    }
  });
});
