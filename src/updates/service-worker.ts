export {};
declare const self: ServiceWorkerGlobalScope;

const PAGE_CACHE = 'page';
const PAGE = './';

// Always asks for the newest page; the saved one is only for when there is no internet.
async function newestPage(request: Request) {
  const cache = await caches.open(PAGE_CACHE);
  try {
    const response = await fetch(request.url, { cache: 'no-cache' });
    if (response.ok) await cache.put(PAGE, response.clone());
    return response;
  } catch (error) {
    const saved = await cache.match(PAGE);
    if (saved) return saved;
    throw error;
  }
}

// The address of a file changes with its content, so a saved file is never out of date.
const savedFile = async (request: Request) =>
  (await caches.match(request, { ignoreVary: true })) ?? fetch(request);

self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (event) => event.waitUntil(self.clients.claim()));
self.addEventListener('fetch', (event) => {
  const { request } = event;
  const { origin, pathname, search } = new URL(request.url);
  if (request.method !== 'GET' || origin !== self.location.origin) return;
  const isPage =
    request.mode === 'navigate' && pathname === new URL(PAGE, self.location.href).pathname;
  const hasVersion = pathname.includes('/app/') || search.startsWith('?v=');
  if (isPage) event.respondWith(newestPage(request));
  else if (hasVersion) event.respondWith(savedFile(request));
});
