import { Vector3 } from 'three';
import { expect, test } from 'vitest';
import { anglesTowards, compassHeading, shortestTurn } from '../../src/navigation/angles.ts';

test('looking towards the balcony is north', () => {
  const { yaw, pitch } = anglesTowards(new Vector3(0, 1, 0), new Vector3(0, 1, -3));
  expect(compassHeading(yaw)).toBe(0);
  expect(pitch).toBeCloseTo(0);
});

test('looking right is east', () => {
  const { yaw } = anglesTowards(new Vector3(0, 0, 0), new Vector3(1, 0, 0));
  expect(compassHeading(yaw)).toBe(90);
});

test('turns take the short way round', () => {
  expect(shortestTurn(Math.PI * 1.5)).toBeCloseTo(-Math.PI / 2);
});
