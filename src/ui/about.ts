import { isTouch } from '../config/quality.ts';
import { byId } from './dom.ts';
import { closePanels } from './panels.ts';

const TOUCH_HELP =
  'Tap a room, or pick one under Rooms, then drag to look around. While walking, tap the floor to go there or use the round pad, and tap a door to open or close it. Pinch to zoom the plan.';
const MOUSE_HELP =
  'Click a room, or pick one under Rooms, then drag to look around. While walking, click the floor to go there, or use the W A S D and arrow keys, and click a door to open or close it. Scroll to zoom the plan.';

export const isAboutOpen = () => !byId('about-dialog').hidden;

export function setAboutOpen(isOpen: boolean) {
  byId('about-dialog').hidden = !isOpen;
  closePanels();
  byId(isOpen ? 'about-close' : 'more-button').focus();
}

export function setUpAbout() {
  byId('about-help').textContent = isTouch ? TOUCH_HELP : MOUSE_HELP;
  byId('about-button').onclick = () => setAboutOpen(!isAboutOpen());
  byId('about-close').onclick = () => setAboutOpen(false);
}
