import { byId } from './dom.ts';

const PANELS: Record<string, string> = {
  'design-panel': 'design-button',
  'rooms-panel': 'rooms-button',
  'light-panel': 'light-button',
  'more-panel': 'more-button',
};

export const openPanelId = () => Object.keys(PANELS).find((panel) => !byId(panel).hidden);

export function openPanel(id: string | null) {
  for (const [panel, button] of Object.entries(PANELS)) {
    byId(panel).hidden = panel !== id;
    byId(button).setAttribute('aria-expanded', String(panel === id));
  }
  document.body.classList.toggle('open', Boolean(id));
}

export const closePanels = () => openPanel(null);

export function closePanelsAndRefocus() {
  const open = openPanelId();
  if (!open) return false;
  closePanels();
  byId(PANELS[open]).focus();
  return true;
}

export function setUpPanels({ onDismiss }: { onDismiss: () => void }) {
  for (const [panel, button] of Object.entries(PANELS))
    byId(button).onclick = () => openPanel(byId(panel).hidden ? panel : null);
  addEventListener('pointerdown', (event) => {
    const isOnFooter = event.target instanceof Element && event.target.closest('footer');
    if (!openPanelId() || isOnFooter) return;
    closePanels();
    onDismiss();
  });
}
