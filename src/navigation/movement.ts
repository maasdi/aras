export type KeyAction = 'forward' | 'back' | 'left' | 'right' | 'turn-left' | 'turn-right';

export interface Movement {
  forward: number;
  sideways: number;
  turn: number;
}

const heldKeys = new Set<KeyAction>();
const joystick = { x: 0, y: 0 };

const held = (action: KeyAction) => (heldKeys.has(action) ? 1 : 0);

export const holdKey = (action: KeyAction) => heldKeys.add(action);
export const releaseKey = (action: KeyAction) => heldKeys.delete(action);
export const releaseAllKeys = () => heldKeys.clear();

export function pushJoystick(x: number, y: number) {
  joystick.x = x;
  joystick.y = y;
}

export const movement = (): Movement => ({
  forward: held('forward') - held('back') - joystick.y,
  sideways: held('right') - held('left') + joystick.x,
  turn: held('turn-left') - held('turn-right'),
});
