import { wake } from '../rendering/frame-loop.ts';
import { isOutside, state } from '../state.ts';
import { isAboutOpen, setAboutOpen } from '../ui/about.ts';
import { closePanelsAndRefocus } from '../ui/panels.ts';
import { closeRoomCard } from './modes.ts';
import { type KeyAction, holdKey, releaseAllKeys, releaseKey } from './movement.ts';
import { stopWalking } from './walker.ts';

const ACTIONS: Record<string, KeyAction | undefined> = {
  KeyW: 'forward',
  ArrowUp: 'forward',
  KeyS: 'back',
  ArrowDown: 'back',
  KeyA: 'left',
  KeyD: 'right',
  ArrowLeft: 'turn-left',
  KeyQ: 'turn-left',
  ArrowRight: 'turn-right',
  KeyE: 'turn-right',
};

function closeTopmost() {
  if (isAboutOpen()) setAboutOpen(false);
  else if (!closePanelsAndRefocus() && state.mode === 'card') closeRoomCard();
}

function isAllowedNow(action: KeyAction, target: EventTarget | null) {
  const isTimeSlider = target instanceof Element && target.id === 'time-slider';
  if (isOutside() || isTimeSlider) return false;
  return state.mode !== 'card' || action.startsWith('turn');
}

function onKeyDown(event: KeyboardEvent) {
  if (event.ctrlKey || event.metaKey || event.altKey) return;
  if (event.code === 'Escape') {
    closeTopmost();
    return;
  }
  const action = ACTIONS[event.code];
  if (!action || !isAllowedNow(action, event.target)) return;
  event.preventDefault();
  holdKey(action);
  stopWalking();
  wake();
}

export function setUpKeyboard() {
  addEventListener('keydown', onKeyDown);
  addEventListener('keyup', ({ code }) => {
    const action = ACTIONS[code];
    if (action) releaseKey(action);
  });
  addEventListener('blur', releaseAllKeys);
}
