import { expect, test } from 'vitest';
import { planToWorld, worldToPlan } from '../../src/config/plan.ts';

test('plan positions survive a round trip', () => {
  const [x, y] = worldToPlan(planToWorld(640, 1330));
  expect(x).toBeCloseTo(640);
  expect(y).toBeCloseTo(1330);
});

test('the home is 8.8 metres wide', () => {
  expect(planToWorld(1421, 0).x - planToWorld(278, 0).x).toBeCloseTo(8.8);
});
