import { createHash } from 'node:crypto';
import { readFileSync, readdirSync } from 'node:fs';
import { join, relative, sep } from 'node:path';
import type { Plugin } from 'vite';

const MODULE_ID = 'virtual:asset-manifest';
const RESOLVED_ID = `\0${MODULE_ID}`;
const VERSION_LENGTH = 8;

function describeFile(path: string) {
  const content = readFileSync(path);
  const hash = createHash('sha256').update(content).digest('hex');
  return { size: content.length, version: hash.slice(0, VERSION_LENGTH) };
}

export function readManifest(folder: string) {
  const files = readdirSync(folder, { recursive: true, withFileTypes: true })
    .filter((entry) => entry.isFile())
    .map((entry) => join(entry.parentPath, entry.name))
    .sort();
  return Object.fromEntries(
    files.map((path) => [relative(folder, path).split(sep).join('/'), describeFile(path)]),
  );
}

// Lists every model and picture with its size and version, so changed files are never served from an old cache.
export function assetManifest(): Plugin {
  let folder: string;
  return {
    name: 'asset-manifest',
    configResolved({ publicDir }) {
      folder = join(publicDir, 'assets');
    },
    resolveId: (id: string) => (id === MODULE_ID ? RESOLVED_ID : null),
    load: (id: string) =>
      id === RESOLVED_ID ? `export default ${JSON.stringify(readManifest(folder))}` : null,
  };
}
