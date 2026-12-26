import { byId } from './dom.ts';

const ERROR_SECONDS = 4;

export function showNotice(text: string) {
  byId('notice').hidden = !text;
  byId('notice').textContent = text;
}

export const hideNotice = () => showNotice('');

export function showErrorNotice(text: string) {
  showNotice(text);
  setTimeout(hideNotice, ERROR_SECONDS * 1000);
}
