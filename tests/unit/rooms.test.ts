import { expect, test } from 'vitest';
import { DESIGNS, DESIGN_IDS } from '../../src/config/designs.ts';
import { planToWorld } from '../../src/config/plan.ts';
import { ROOMS, findRoom, roomAt, roomInDesign, roomNumber } from '../../src/config/rooms.ts';

test.each(ROOMS)('$name contains its own marker in every design', (room) => {
  for (const design of DESIGN_IDS)
    expect(roomAt(planToWorld(...roomInDesign(room, design).marker))?.id).toBe(room.id);
});

test('nothing is found outside the home', () => {
  expect(roomAt(planToWorld(0, 0))).toBeUndefined();
});

test('a design can change the note and view of a room', () => {
  const living = findRoom('living');
  expect(roomInDesign(living, 'show-unit')).toEqual(living);
  expect(roomInDesign(living, 'walnut-cafe')).toMatchObject({
    name: 'Living',
    ...DESIGNS['walnut-cafe'].rooms?.living,
  });
});

test('designs only change rooms that exist', () => {
  for (const { rooms = {} } of Object.values(DESIGNS))
    for (const id of Object.keys(rooms)) expect(ROOMS.map((room) => room.id)).toContain(id);
});

test('rooms are numbered from one', () => {
  expect(ROOMS.map(roomNumber)).toEqual([1, 2, 3, 4, 5, 6, 7, 8, 9, 10]);
});
