import { expect, test } from 'vitest';
import { readChoices } from '../../src/saved-choices.ts';

test('good choices come back as they were saved', () => {
  const choices = { design: 'walnut-cafe', hour: 10.5, lampsOn: false, closedDoors: ['bed2'] };
  expect(readChoices(JSON.stringify(choices))).toEqual(choices);
});

test.each([
  ['nothing saved', null],
  ['broken text', '{"hour":'],
  ['an empty value', 'null'],
  ['a design that no longer exists', '{"design":"walnut-gallery"}'],
  ['an hour outside the slider', '{"hour":3}'],
  ['a wrong kind of value', '{"lampsOn":"no","closedDoors":"bed2"}'],
  ['an unknown choice', '{"toString":true,"measuring":true}'],
])('%s is ignored', (_, text) => {
  expect(readChoices(text)).toEqual({});
});
