import { prefersReducedMotion, quality } from '../config/quality.ts';
import { isFlying } from '../navigation/flight.ts';
import { OUTSIDE_FIELD_OF_VIEW, outsideShift } from '../navigation/viewpoints.ts';
import { isOutside, state } from '../state.ts';
import { byId } from '../ui/dom.ts';
import { resizeReflections } from './reflections.ts';
import { camera, canvas, renderer } from './stage.ts';

const MAX_PIXEL_RATIO = Math.min(devicePixelRatio || 1, quality.pixelRatio);
const MIN_PIXEL_RATIO = 0.8;

export const viewport = { x: 0, y: 0, width: innerWidth, height: innerHeight };
const shift = { x: 0, y: 0 };
let pixelRatio = MAX_PIXEL_RATIO;
renderer.setPixelRatio(pixelRatio);

function insideFieldOfView(aspect: number) {
  if (aspect < 0.8) return 76;
  return aspect < 1.2 ? 72 : 60;
}

function applyShift() {
  const { width, height } = viewport;
  if (isOutside() || isFlying())
    camera.setViewOffset(width, height, shift.x * width, shift.y * height, width, height);
  else camera.clearViewOffset();
}

function updateCamera() {
  camera.aspect = viewport.width / viewport.height;
  camera.fov = isOutside() ? OUTSIDE_FIELD_OF_VIEW : insideFieldOfView(camera.aspect);
  camera.updateProjectionMatrix();
  applyShift();
}

function resizeRenderer(ratio: number) {
  renderer.setPixelRatio(ratio);
  renderer.setSize(viewport.width, viewport.height, false);
}

export function updateSize() {
  resizeRenderer(pixelRatio);
  resizeReflections(viewport.width * pixelRatio, viewport.height * pixelRatio);
  updateCamera();
}

export function layoutView() {
  const isCard = state.mode === 'card';
  const card = byId('card');
  const frame = byId('card-frame');
  Object.assign(
    viewport,
    isCard
      ? {
          x: card.offsetLeft + frame.offsetLeft,
          y: card.offsetTop + frame.offsetTop,
          width: Math.max(40, frame.offsetWidth),
          height: Math.max(40, frame.offsetHeight),
        }
      : { x: 0, y: 0, width: innerWidth, height: innerHeight },
  );
  const { x, y, width, height } = viewport;
  Object.assign(
    canvas.style,
    isCard
      ? { left: `${x}px`, top: `${y}px`, width: `${width}px`, height: `${height}px` }
      : { left: '', top: '', width: '', height: '' },
  );
  updateSize();
}

export function easeShift(seconds: number) {
  const goal = outsideShift(state.mode);
  const amount = prefersReducedMotion || !isOutside() ? 1 : 1 - Math.exp(-seconds * 3);
  shift.x += (goal.x - shift.x) * amount;
  shift.y += (goal.y - shift.y) * amount;
  if (isOutside()) applyShift();
}

export function lowerSharpness() {
  if (pixelRatio <= MIN_PIXEL_RATIO) return;
  pixelRatio = Math.max(MIN_PIXEL_RATIO, pixelRatio * 0.8);
  updateSize();
}

export function drawSharp(draw: () => void) {
  if (pixelRatio >= MAX_PIXEL_RATIO) return;
  resizeRenderer(MAX_PIXEL_RATIO);
  draw();
}

export function withTemporarySize(
  { width, height }: { width: number; height: number },
  work: () => void,
) {
  const previous = { ...viewport };
  const previousRatio = pixelRatio;
  Object.assign(viewport, { width, height });
  pixelRatio = 1;
  updateSize();
  work();
  pixelRatio = previousRatio;
  Object.assign(viewport, previous);
}
