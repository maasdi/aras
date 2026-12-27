import { type Page, test as base, expect } from '@playwright/test';
import type { AppState } from '../../../src/state.ts';
import type { DesignId, Mode } from '../../../src/types.ts';

export type ScreenPoint = [x: number, y: number];

const PANEL_BUTTONS: Record<string, string | undefined> = {
  'overview-button': 'rooms-button',
  'plan-button': 'rooms-button',
  'lamps-switch': 'light-button',
  'time-slider': 'light-button',
  'furniture-switch': 'more-button',
  'doors-switch': 'more-button',
  'movie-switch': 'more-button',
  'fans-switch': 'more-button',
  'map-switch': 'more-button',
  'measure-button': 'more-button',
  'about-button': 'more-button',
};

function panelButtonFor(id: string) {
  if (id.startsWith('room-')) return 'rooms-button';
  if (id.startsWith('design-') && id !== 'design-button') return 'design-button';
  return PANEL_BUTTONS[id];
}

export class HomePage {
  readonly page: Page;
  readonly errors: string[] = [];

  constructor(page: Page) {
    this.page = page;
    page.on('pageerror', (error) => this.errors.push(error.message));
    page.on('console', (message) => {
      const isBlockedFont = message.text().includes('ERR_FAILED');
      if (message.type() === 'error' && !isBlockedFont) this.errors.push(message.text());
    });
  }

  async open() {
    await this.page.route('https://fonts.googleapis.com/**', (route) => route.abort());
    await this.page.goto('./');
    await this.page.waitForFunction(() => window.walkthrough, null, { timeout: 200_000 });
  }

  element(id: string) {
    return this.page.locator(`#${id}`);
  }

  async reveal(id: string) {
    const panelButton = panelButtonFor(id);
    if (panelButton && !(await this.element(id).isVisible())) await this.press(panelButton);
  }

  async press(id: string) {
    await this.reveal(id);
    if (await this.page.evaluate(() => matchMedia('(pointer:coarse)').matches))
      await this.element(id).tap();
    else await this.element(id).click();
  }

  async tapScreen(...[x, y]: ScreenPoint) {
    if (await this.page.evaluate(() => matchMedia('(pointer:coarse)').matches))
      await this.page.touchscreen.tap(x, y);
    else await this.page.mouse.click(x, y);
  }

  async state<Key extends keyof AppState>(key: Key) {
    const state = await this.page.evaluate(() => window.walkthrough.state);
    return state[key];
  }

  cameraPosition() {
    return this.page.evaluate(() => window.walkthrough.camera.position.toArray());
  }

  expectMode(mode: Mode) {
    return expect.poll(() => this.state('mode')).toBe(mode);
  }

  async waitUntilStill() {
    let previous: string | undefined;
    await expect
      .poll(
        async () => {
          const position = (await this.cameraPosition()).join();
          const isStill = position === previous;
          previous = position;
          return isStill;
        },
        { intervals: [900], timeout: 30_000 },
      )
      .toBe(true);
  }

  async waitUntilReady() {
    await expect(this.element('notice')).toBeHidden({ timeout: 120_000 });
    await this.page.waitForTimeout(700);
  }

  async chooseDesign(id: DesignId) {
    await this.press(`design-${id}`);
    await expect.poll(() => this.state('design'), { timeout: 400_000 }).toBe(id);
    await this.waitUntilReady();
  }

  async setFurniture(isIn: boolean) {
    await this.press('furniture-switch');
    await expect.poll(() => this.state('furnitureIn'), { timeout: 120_000 }).toBe(isIn);
    await this.waitUntilReady();
    await expect(this.element('furniture-switch')).toHaveAttribute('aria-pressed', String(isIn));
  }

  visibleFurnitureCount() {
    return this.page.evaluate(() => {
      let count = 0;
      window.walkthrough.scene.traverse((node) => {
        if ('isMesh' in node && node.visible && node.userData.movable) count++;
      });
      return count;
    });
  }

  isMoviePlaying() {
    return this.page.evaluate(() => {
      const picture = window.walkthrough.scene.getObjectByName('movie-picture');
      return Boolean(picture?.parent?.visible);
    });
  }

  screenPositionOf(x: number, z: number): Promise<ScreenPoint> {
    return this.page.evaluate(
      ([worldX, worldZ]): [number, number] => {
        const { camera } = window.walkthrough;
        const spot = camera.position.clone().set(worldX, 0, worldZ).project(camera);
        return [((spot.x + 1) / 2) * innerWidth, ((1 - spot.y) / 2) * innerHeight];
      },
      [x, z],
    );
  }
}

export const test = base.extend<{ home: HomePage }>({
  home: async ({ page }, use) => {
    const home = new HomePage(page);
    await home.open();
    await use(home);
    expect(home.errors).toEqual([]);
  },
});

export const PHONE = { viewport: { width: 390, height: 780 }, hasTouch: true, isMobile: true };
export const SMALL_PHONE = { ...PHONE, viewport: { width: 360, height: 780 } };
export const SIDEWAYS_PHONE = { ...PHONE, viewport: { width: 780, height: 390 } };
export const COMPUTER = { viewport: { width: 900, height: 620 } };

export { expect };
