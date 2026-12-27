import manifest from 'virtual:asset-manifest';
import { DESIGNS } from '../config/designs.ts';
import { isTouch } from '../config/quality.ts';
import { state } from '../state.ts';
import type { Design } from '../types.ts';
import { showProgress } from './progress.ts';

const PHONE_FOLDER = 'phone/';
export const DAY_VIEW = 'surroundings/day.webp';

const isEmptyRoomFile = (path: string) => path.includes('/empty-');
const isOtherDesign = (path: string) =>
  path.startsWith('designs/') && !path.startsWith(`${DESIGNS[state.design].folder}/`);

export const assetPaths = Object.keys(manifest).filter((path) => !path.startsWith(PHONE_FOLDER));

// Phones get smaller copies of large pictures.
function fileFor(path: string) {
  const phoneCopy = PHONE_FOLDER + path;
  return isTouch && phoneCopy in manifest ? phoneCopy : path;
}

const totalSize = (wanted: (path: string) => boolean) =>
  assetPaths.filter(wanted).reduce((sum, path) => sum + manifest[fileFor(path)].size, 0);

const firstVisitSize = totalSize(
  (path) => !isEmptyRoomFile(path) && !isOtherDesign(path) && path !== DAY_VIEW,
);
let receivedSize = 0;
const usedPaths = new Set<string>();

export const designSize = (design: Design) =>
  totalSize((path) => path.startsWith(`${design.folder}/`) && !isEmptyRoomFile(path));
export const received = () => receivedSize;
export const isAlreadyUsed = (path: string) => usedPaths.has(path);
export const versionOf = (path: string) => manifest[fileFor(path)].version;
export const urlOf = (path: string) =>
  `${import.meta.env.BASE_URL}assets/${fileFor(path)}?v=${versionOf(path)}`;

export async function download(path: string, { counted = true } = {}): Promise<Blob> {
  const response = await fetch(urlOf(path));
  if (!response.ok || !response.body) throw new Error(`${path} ${response.status}`);
  const reader = response.body.getReader();
  const chunks: BlobPart[] = [];
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    chunks.push(value);
    if (!counted) continue;
    receivedSize += value.length;
    showProgress(Math.min(99, Math.round((receivedSize / firstVisitSize) * 100)));
  }
  usedPaths.add(path);
  return new Blob(chunks);
}

export const downloadJson = async <T>(path: string): Promise<T> =>
  JSON.parse(await (await download(path)).text());
