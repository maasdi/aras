import type { Vector3 } from 'three';
import { EYE_HEIGHT } from '../config/dimensions.ts';
import { planToWorld } from '../config/plan.ts';
import { ROOMS, findRoom } from '../config/rooms.ts';
import { draw } from '../rendering/draw.ts';
import { step, wake } from '../rendering/frame-loop.ts';
import { camera, canvas } from '../rendering/stage.ts';
import { layoutView } from '../rendering/viewport.ts';
import { updateVisibility } from '../scene/visibility.ts';
import { isOutside, outsideMode, state } from '../state.ts';
import type { Mode, OutsideMode, Room, RoomId } from '../types.ts';
import { byId } from '../ui/dom.ts';
import { closePanels } from '../ui/panels.ts';
import { copyViewToBackdrop, describeCard, fadeViewIn } from '../ui/room-card.ts';
import { resetMeasurement } from '../ui/tape-measure.ts';
import {
  cancelFlight,
  finishFlightNow,
  isFlying,
  rotationLookingAt,
  startFlight,
} from './flight.ts';
import { orbit, resetOutsideCamera, startOrbiting } from './orbit.ts';
import { OUTSIDE_TARGETS, outsideViewpoint } from './viewpoints.ts';
import { placeInRoom, stopWalking, walker, walkTo, walkToRoom } from './walker.ts';

const MODES: Mode[] = ['overview', 'plan', 'card', 'walk'];
const ABOVE_ROOM_HEIGHT = 6;
const FLIGHT_SECONDS = 1.7;
const TINY_STEP = 0.001;

let cardOpener: Element | null = null;
let modeBeforeCard: OutsideMode = 'plan';

function setMode(mode: Mode) {
  state.mode = mode;
  document.body.classList.remove(...MODES);
  document.body.classList.add(mode);
  byId('overview-button').setAttribute('aria-pressed', String(mode === 'overview'));
  byId('plan-button').setAttribute('aria-pressed', String(mode === 'plan'));
  byId('walk-button').textContent = mode === 'walk' ? 'Leave walk' : 'Walk inside';
  byId('measure-button').hidden = mode === 'card';
  byId('map-switch').hidden = mode !== 'walk';
  byId('card').hidden = mode !== 'card';
  closePanels();
  resetMeasurement();
  layoutView();
  wake();
}

function riseAboveRoom({ area: [left, top, right, bottom] }: Room) {
  const above = planToWorld((left + right) / 2, (top + bottom) / 2, ABOVE_ROOM_HEIGHT);
  camera.position.copy(above);
  camera.lookAt(above.x, 0, above.z - 0.01);
}

export function goOutside(mode: OutsideMode) {
  if (state.mode === mode && !isFlying()) return;
  const wasInside = !isOutside();
  stopWalking();
  setMode(mode);
  updateVisibility();
  if (wasInside && walker.visited) riseAboveRoom(findRoom(walker.visited.roomId));
  const position = outsideViewpoint(mode);
  orbit.enabled = false;
  startFlight({
    to: { position, rotation: rotationLookingAt(position, OUTSIDE_TARGETS[mode]) },
    seconds: FLIGHT_SECONDS,
    onArrival: () => startOrbiting(mode),
  });
  wake();
}

function enterRoomView(roomId: RoomId) {
  placeInRoom(roomId);
  describeCard(roomId);
}

export function openRoomCard(roomId: RoomId) {
  if (state.mode === 'card') {
    enterRoomView(roomId);
    step(TINY_STEP);
    wake();
    return;
  }
  finishFlightNow();
  cardOpener = document.activeElement;
  modeBeforeCard = outsideMode() ?? 'plan';
  copyViewToBackdrop();
  orbit.enabled = false;
  canvas.style.opacity = '0';
  enterRoomView(roomId);
  setMode('card');
  updateVisibility();
  step(TINY_STEP);
  draw();
  fadeViewIn();
  byId('card-close').focus({ preventScroll: true });
}

export function closeRoomCard() {
  setMode(modeBeforeCard);
  updateVisibility();
  resetOutsideCamera(modeBeforeCard);
  orbit.enabled = true;
  camera.lookAt(OUTSIDE_TARGETS[modeBeforeCard]);
  orbit.update();
  if (cardOpener instanceof HTMLElement) cardOpener.focus({ preventScroll: true });
}

export function startWalking(roomId?: RoomId) {
  orbit.enabled = false;
  cancelFlight();
  if (roomId) placeInRoom(roomId);
  setMode('walk');
  updateVisibility();
  canvas.focus({ preventScroll: true });
}

export function walkToPoint(point: Vector3) {
  walkTo(point.clone().setY(EYE_HEIGHT));
  wake();
}

export function visitRoom(roomId: RoomId) {
  if (state.mode === 'walk') {
    walkToRoom(roomId);
    wake();
  } else openRoomCard(roomId);
}

export function setUpModeButtons() {
  byId('overview-button').onclick = () => goOutside('overview');
  byId('plan-button').onclick = () => goOutside('plan');
  byId('walk-button').onclick = () =>
    state.mode === 'walk' ? goOutside('plan') : startWalking(ROOMS[0].id);
  byId('card-close').onclick = closeRoomCard;
  byId('walk-from-card').onclick = () => startWalking();
}
