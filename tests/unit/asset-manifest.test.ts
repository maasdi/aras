import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { afterEach, beforeEach, expect, test } from 'vitest';
import { readManifest } from '../../scripts/asset-manifest.ts';

let folder: string;

beforeEach(() => {
  folder = mkdtempSync(join(tmpdir(), 'assets-'));
  mkdirSync(join(folder, 'textures'));
});
afterEach(() => rmSync(folder, { recursive: true }));

test('a changed file gets a new version', () => {
  const path = join(folder, 'textures', 'oak.webp');
  writeFileSync(path, 'first');
  const before = readManifest(folder)['textures/oak.webp'];
  writeFileSync(path, 'other');
  const after = readManifest(folder)['textures/oak.webp'];
  expect(before.size).toBe(5);
  expect(after.version).not.toBe(before.version);
});
