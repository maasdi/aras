import { assetPaths, isAlreadyUsed, urlOf, versionOf } from '../loading/downloads.ts';

const FILE_CACHE = 'files';

interface WantedFile {
  url: string;
  version?: string;
  isUsed: boolean;
}

const absolute = (url: string) => new URL(url, location.href).href;

function pageFiles(): WantedFile[] {
  const elements = document.querySelectorAll<HTMLScriptElement | HTMLLinkElement>(
    'script[src], link[rel="stylesheet"]',
  );
  return [...elements]
    .map((element) => ('src' in element ? element.src : element.href))
    .filter((url) => new URL(url).origin === location.origin)
    .map((url) => ({ url, isUsed: true }));
}

const assetFiles = (): WantedFile[] =>
  assetPaths.map((path) => ({
    url: absolute(urlOf(path)),
    version: versionOf(path),
    isUsed: isAlreadyUsed(path),
  }));

function wantsLessData() {
  const { connection } = navigator as Navigator & {
    connection?: { saveData?: boolean; effectiveType?: string };
  };
  return Boolean(connection?.saveData || /2g|3g/.test(connection?.effectiveType ?? ''));
}

async function versionOfContent(content: ArrayBuffer) {
  const hash = new Uint8Array(await crypto.subtle.digest('SHA-256', content));
  return [...hash].map((byte) => byte.toString(16).padStart(2, '0')).join('');
}

// During an update the server can answer with another version, which must not be kept.
async function saveFile(cache: Cache, { url, version }: WantedFile) {
  const response = await fetch(url, { priority: 'low' });
  if (!response.ok) return;
  const content = await response.arrayBuffer();
  if (version && !(await versionOfContent(content)).startsWith(version)) return;
  const type = response.headers.get('content-type') ?? '';
  await cache.put(url, new Response(content, { headers: { 'content-type': type } }));
}

async function removeOldFiles(cache: Cache, wanted: WantedFile[]) {
  const wantedUrls = new Set(wanted.map(({ url }) => url));
  for (const { url } of await cache.keys()) if (!wantedUrls.has(url)) await cache.delete(url);
}

/** Keeps this version's files on the device and quietly fetches the ones not needed yet. */
export async function saveFilesForNextVisit() {
  if (!('serviceWorker' in navigator)) return;
  try {
    await navigator.serviceWorker.register(`${import.meta.env.BASE_URL}service-worker.js`);
    const cache = await caches.open(FILE_CACHE);
    const wanted = [...pageFiles(), ...assetFiles()];
    await removeOldFiles(cache, wanted);
    const saved = new Set((await cache.keys()).map(({ url }) => url));
    const missing = wanted.filter(({ url }) => !saved.has(url));
    for (const file of missing.filter(({ isUsed }) => isUsed)) await saveFile(cache, file);
    if (wantsLessData()) return;
    for (const file of missing.filter(({ isUsed }) => !isUsed)) await saveFile(cache, file);
  } catch (error) {
    console.warn('Files could not be kept for the next visit', error);
  }
}
