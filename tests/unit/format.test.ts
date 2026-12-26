import { expect, test } from 'vitest';
import { formatClock, formatDistance } from '../../src/ui/format.ts';

test.each([
  [8, '8:00 AM'],
  [12, '12:00 PM'],
  [19.25, '7:15 PM'],
  [21.99, '10:00 PM'],
])('hour %s reads %s', (hour, text) => {
  expect(formatClock(hour)).toBe(text);
});

test('distances show metres, feet and inches', () => {
  expect(formatDistance(3)).toBe('About 3.00 m (9 ft 10 in)');
});
