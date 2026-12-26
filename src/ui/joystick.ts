import { isTouch } from '../config/quality.ts';
import { pushJoystick } from '../navigation/movement.ts';
import { stopWalking } from '../navigation/walker.ts';
import { wake } from '../rendering/frame-loop.ts';
import { byId } from './dom.ts';

const RADIUS = 52;
const FULL_PUSH = 40;
const KNOB_TRAVEL = 34;

export function setUpJoystick() {
  if (isTouch) document.body.classList.add('touch');
  const pad = byId('joystick');
  const knob = byId('joystick-knob');
  let activePointer: number | null = null;

  const push = ({ clientX, clientY }: PointerEvent) => {
    const { left, top } = pad.getBoundingClientRect();
    const x = (clientX - left - RADIUS) / FULL_PUSH;
    const y = (clientY - top - RADIUS) / FULL_PUSH;
    const strength = Math.max(1, Math.hypot(x, y));
    pushJoystick(x / strength, y / strength);
    knob.style.transform = `translate(${(x / strength) * KNOB_TRAVEL}px,${(y / strength) * KNOB_TRAVEL}px)`;
    stopWalking();
    wake();
  };
  const release = () => {
    activePointer = null;
    pushJoystick(0, 0);
    knob.style.transform = '';
  };

  pad.addEventListener('pointerdown', (event) => {
    activePointer = event.pointerId;
    pad.setPointerCapture(event.pointerId);
    push(event);
  });
  pad.addEventListener('pointermove', (event) => {
    if (event.pointerId === activePointer) push(event);
  });
  pad.addEventListener('pointerup', release);
  pad.addEventListener('pointercancel', release);
}
