import manifest from 'virtual:asset-manifest';
import { DEFAULT_DESIGN, DESIGNS } from '../config/designs.ts';
import type { Design } from '../types.ts';
import { showProgress } from './progress.ts';

const isEmptyRoomFile = (path: string) => path.includes('/empty-');
const isOtherDesign = (path: string) =>
  path.startsWith('designs/') && !path.startsWith(`${DESIGNS[DEFAULT_DESIGN].folder}/`);

const totalSize = (wanted: (path: string) => boolean) =>
  Object.entries(manifest).reduce((sum, [path, file]) => sum + (wanted(path) ? file.size : 0), 0);

const firstVisitSize = totalSize((path) => !isEmptyRoomFile(path) && !isOtherDesign(path));
let receivedSize = 0;

export const assetPaths = Object.keys(manifest);
export const designSize = (design: Design) =>
  totalSize((path) => path.startsWith(`${design.folder}/`) && !isEmptyRoomFile(path));
export const received = () => receivedSize;

export async function download(path: string, { counted = true } = {}): Promise<Blob> {
  const response = await fetch(
    `${import.meta.env.BASE_URL}assets/${path}?v=${manifest[path].version}`,
  );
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
  return new Blob(chunks);
}

export const downloadJson = async <T>(path: string): Promise<T> =>
  JSON.parse(await (await download(path)).text());
