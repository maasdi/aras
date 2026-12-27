import { advanceFlight, isFlying } from '../navigation/flight.ts';
import { orbit } from '../navigation/orbit.ts';
import { advanceWalker, aimCamera } from '../navigation/walker.ts';
import { advanceDoors } from '../scene/doors.ts';
import { advanceFans } from '../scene/fans.ts';
import { isOutside } from '../state.ts';
import { draw } from './draw.ts';
import { camera } from './stage.ts';
import { drawSharp, easeShift, lowerSharpness } from './viewport.ts';

const FRAMES_BEFORE_SLEEP = 40;
const SLOW_FRAME_SECONDS = 0.034;
const SLOW_FRAMES_BEFORE_LOWERING = 25;
const PAUSE_SECONDS = 0.5;

let isRunning = false;
let lastTime = 0;
let idleFrames = 0;
let slowFrames = 0;
let isFrameSkipped = false;
let isBeingTouched = () => false;

export function keepAwakeWhile(condition: () => boolean) {
  isBeingTouched = condition;
}

export function wake() {
  idleFrames = 0;
  if (isRunning) return;
  isRunning = true;
  lastTime = performance.now();
  requestAnimationFrame(runFrame);
}

export function step(seconds: number) {
  easeShift(seconds);
  const areDoorsMoving = advanceDoors(seconds);
  if (isFlying()) {
    advanceFlight(seconds);
    return true;
  }
  if (isOutside()) return orbit.update() || areDoorsMoving;
  const isWalking = advanceWalker(seconds);
  aimCamera(camera);
  return isWalking || areDoorsMoving;
}

function watchSpeed(frameSeconds: number) {
  slowFrames = frameSeconds > SLOW_FRAME_SECONDS ? slowFrames + 1 : Math.max(0, slowFrames - 1);
  if (slowFrames <= SLOW_FRAMES_BEFORE_LOWERING) return;
  lowerSharpness();
  slowFrames = 0;
}

function runFrame(time: number) {
  const frameSeconds = (time - lastTime) / 1000;
  lastTime = time;
  const seconds = Math.min(0.05, Math.max(0.001, frameSeconds));
  const active = step(seconds);
  const isFanTurning = advanceFans(seconds);
  const isResting = !active && idleFrames >= FRAMES_BEFORE_SLEEP;
  // Half the pictures are enough when only a fan moves, and keep a phone cool.
  isFrameSkipped = isResting && !isFrameSkipped;
  if (!isFrameSkipped) draw();
  idleFrames = active || isBeingTouched() ? 0 : idleFrames + 1;
  if (active && frameSeconds < PAUSE_SECONDS) watchSpeed(frameSeconds);
  if (idleFrames < FRAMES_BEFORE_SLEEP) {
    requestAnimationFrame(runFrame);
    return;
  }
  if (idleFrames === FRAMES_BEFORE_SLEEP) drawSharp(draw);
  if (isFanTurning) {
    requestAnimationFrame(runFrame);
    return;
  }
  isRunning = false;
}
