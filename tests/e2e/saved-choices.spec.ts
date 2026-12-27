import { COMPUTER, HomePage, expect, test } from './support/home-page.ts';

test.use(COMPUTER);

test('every choice is still there after a refresh', async ({ home, page }) => {
  await home.chooseDesign('walnut-cafe');
  await home.press('fans-switch');
  await home.press('movie-switch');
  await home.press('doors-switch');
  await home.setFurniture(false);
  await home.press('lamps-switch');
  await home.element('time-slider').fill('10');
  await home.press('walk-button');
  await home.press('map-switch');

  const downloads: string[] = [];
  page.on('request', (request) => downloads.push(request.url()));
  await home.open();
  expect(await page.evaluate(() => window.walkthrough.state)).toMatchObject({
    design: 'walnut-cafe',
    mode: 'overview',
    hour: 10,
    lampsOn: false,
    furnitureIn: false,
    movieOn: false,
    fansOn: true,
    mapShown: true,
  });
  const orderOf = (file: string) => downloads.findIndex((url) => url.includes(file));
  expect(orderOf('walnut-cafe/home.glb')).toBeGreaterThan(-1);
  expect(orderOf('surroundings/day')).toBeGreaterThan(-1);
  expect(orderOf('surroundings/day')).toBeLessThan(orderOf('walnut-cafe/lightmaps/loose-lamps'));
  const homeOpened = orderOf('walnut-cafe/lightmaps/empty-lamps');
  expect(downloads.slice(0, homeOpened).join()).not.toContain('show-unit');

  await expect(home.element('location')).toContainText('Walnut Café');
  await expect(home.element('design-walnut-cafe')).toHaveAttribute('aria-current', 'true');
  await expect(home.element('clock')).toHaveText('10:00 AM');
  await expect(home.element('time-slider')).toHaveValue('10');
  for (const id of ['lamps-switch', 'furniture-switch', 'doors-switch'])
    await expect(home.element(id)).toHaveAttribute('aria-pressed', 'false');
  expect(await home.visibleFurnitureCount()).toBe(0);
  await home.press('walk-button');
  await expect(home.element('mini-map')).toBeVisible();

  await home.setFurniture(true);
  expect(await home.isMoviePlaying()).toBe(false);
  await home.press('doors-switch');
  await expect(home.element('doors-switch')).toHaveAttribute('aria-pressed', 'true');
});

test('a saved design that cannot load gives way to the normal page', async ({ page }) => {
  await page.addInitScript(() =>
    localStorage.setItem('aras-choices', JSON.stringify({ design: 'walnut-cafe' })),
  );
  let brokenLoads = 0;
  await page.route(/walnut-cafe\/home\.glb/, (route) => {
    brokenLoads++;
    return route.fulfill({ body: 'broken' });
  });
  const home = new HomePage(page);
  await home.open();
  expect(brokenLoads).toBeGreaterThan(0);
  expect(await home.state('design')).toBe('show-unit');
  await expect(home.element('loading')).toHaveClass(/done/);
});
