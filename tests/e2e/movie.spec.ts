import { COMPUTER, SMALL_PHONE, expect, test } from './support/home-page.ts';

for (const [device, options] of Object.entries({ computer: COMPUTER, phone: SMALL_PHONE }))
  test.describe(device, () => {
    test.use(options);

    test('the movie plays only in the furnished Walnut Café', async ({ home }) => {
      await home.press('more-button');
      await expect(home.element('movie-switch')).toBeHidden();
      await home.chooseDesign('walnut-cafe');
      expect(await home.isMoviePlaying()).toBe(true);

      await home.press('movie-switch');
      expect(await home.isMoviePlaying()).toBe(false);
      await home.press('movie-switch');
      expect(await home.isMoviePlaying()).toBe(true);

      await home.setFurniture(false);
      expect(await home.isMoviePlaying()).toBe(false);
      await expect(home.element('movie-switch')).toBeHidden();
      await home.setFurniture(true);
      expect(await home.isMoviePlaying()).toBe(true);

      await home.chooseDesign('show-unit');
      expect(await home.isMoviePlaying()).toBe(false);
    });
  });
