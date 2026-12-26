import { expect, test } from 'vitest';
import { daylightAt } from '../../src/config/daylight.ts';

test('noon is bright and has no evening light', () => {
  expect(daylightAt(12)).toMatchObject({ daylight: [1, 0.98, 0.95], evening: 0, sky: 1.25 });
});

test('light changes gradually between two times', () => {
  const { sky, lamps } = daylightAt(10);
  expect(sky).toBeCloseTo((1.1 + 1.25) / 2);
  expect(lamps).toBeCloseTo((0.7 + 0.6) / 2);
});

test('times outside the day use the nearest known light', () => {
  expect(daylightAt(3).daylight).toEqual(daylightAt(8).daylight);
  expect(daylightAt(24).sky).toBeCloseTo(daylightAt(22).sky);
});
