import { Vector3 } from 'three';
import { expect, test } from 'vitest';
import { type Obstacle, WalkGrid } from '../../src/navigation/walk-grid.ts';

const START = new Vector3(2, 0, -5);
const ACROSS = new Vector3(6, 0, -5);
const wallWithGap: Obstacle[] = [[3.9, 0, 4.1, 8]];
const closedWall: Obstacle[] = [[3.9, 0, 4.1, 10.4]];

test('an open floor is crossed in a straight line', () => {
  expect(new WalkGrid([], START).findPath(START, ACROSS)).toHaveLength(1);
});

test('the path goes around a wall without touching it', () => {
  const grid = new WalkGrid(wallWithGap, START);
  const path = grid.findPath(START, ACROSS);
  expect(path.length).toBeGreaterThan(1);
  expect(Math.max(...path.map(({ z }) => -z))).toBeGreaterThan(8);
  for (const { x, z } of path) expect(grid.isFree(x, z)).toBe(true);
});

test('a room with no opening cannot be entered', () => {
  const grid = new WalkGrid(closedWall, START);
  expect(grid.isFree(ACROSS.x, ACROSS.z)).toBe(false);
  expect(grid.nearestStandingPoint(ACROSS).x).toBeLessThan(3.9);
});

test('outside the home is never free', () => {
  expect(new WalkGrid([], START).isFree(-1, 1)).toBe(false);
});
