import { byId } from '../ui/dom.ts';

const CHECK_INTERVAL = 10 * 60_000;
const SHORTEST_PAUSE = 60_000;

const versionIn = (page: Document) =>
  page.querySelector<HTMLMetaElement>('meta[name="version"]')?.content;

let lastCheck = Date.now();

async function offerNewVersion() {
  if (document.hidden || Date.now() - lastCheck < SHORTEST_PAUSE) return;
  lastCheck = Date.now();
  try {
    const response = await fetch(import.meta.env.BASE_URL, { cache: 'no-cache' });
    if (!response.ok) return;
    const newest = versionIn(new DOMParser().parseFromString(await response.text(), 'text/html'));
    if (newest && newest !== versionIn(document)) byId('new-version').hidden = false;
  } catch {
    // Without internet there is nothing to offer; the next check tries again.
  }
}

export function watchForNewVersion() {
  byId('new-version').onclick = () => location.reload();
  document.addEventListener('visibilitychange', offerNewVersion);
  setInterval(offerNewVersion, CHECK_INTERVAL);
}
