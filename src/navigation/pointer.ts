import * as THREE from 'three';
import { CUTAWAY_HEIGHT } from '../config/dimensions.ts';
import { roomAt } from '../config/rooms.ts';
import { wake } from '../rendering/frame-loop.ts';
import { camera, canvas } from '../rendering/stage.ts';
import { viewport } from '../rendering/viewport.ts';
import { toggleDoor } from '../scene/doors.ts';
import { type HomeMesh, home } from '../scene/home.ts';
import { isOutside, state } from '../state.ts';
import { isMeasuring, measureAt } from '../ui/tape-measure.ts';
import { isFlying } from './flight.ts';
import { openRoomCard, walkToPoint } from './modes.ts';
import { pushForward, turnBy, walker } from './walker.ts';

const DRAG_THRESHOLD = 8;
const TOUCH_SENSITIVITY = 1.5;
const MOUSE_SENSITIVITY = 1.25;
const WHEEL_SPEED = 0.004;

const pointers = new Map<number, { x: number; y: number }>();
const raycaster = new THREE.Raycaster();
let draggedDistance = 0;
let usedSeveralFingers = false;

export const isPointerDown = () => pointers.size > 0;
export const ignoreCurrentTap = () => {
  draggedDistance = Infinity;
};

function isFacingCamera({ face, object }: THREE.Intersection<HomeMesh>) {
  if (!face || object.material.side === THREE.DoubleSide) return true;
  const normal = face.normal.clone().transformDirection(object.matrixWorld);
  return normal.dot(raycaster.ray.direction) < 0;
}

const isGlass = (mesh: HomeMesh) => mesh.userData.name === 'glass';

function surfaceAt(screenX: number, screenY: number) {
  const spot = new THREE.Vector2(
    ((screenX - viewport.x) / viewport.width) * 2 - 1,
    1 - ((screenY - viewport.y) / viewport.height) * 2,
  );
  raycaster.setFromCamera(spot, camera);
  const visible = home.pickable.filter((mesh) => mesh.visible && !(isMeasuring() && isGlass(mesh)));
  return raycaster

    .intersectObjects<HomeMesh>(visible, false)
    .find((hit) => (!isOutside() || hit.point.y < CUTAWAY_HEIGHT) && isFacingCamera(hit));
}

function handleTap(screenX: number, screenY: number) {
  const surface = surfaceAt(screenX, screenY);
  if (!surface) return;
  const { point, object } = surface;
  const { door } = object.userData;
  if (isMeasuring()) measureAt(point);
  else if (door && !isOutside()) toggleDoor(door);
  else if (state.mode === 'walk') walkToPoint(point);
  else if (isOutside()) {
    const room = roomAt(point);
    if (room) openRoomCard(room.id);
  }
}

function onPointerDown(event: PointerEvent) {
  canvas.setPointerCapture(event.pointerId);
  usedSeveralFingers = isPointerDown();
  if (!usedSeveralFingers) draggedDistance = 0;
  pointers.set(event.pointerId, { x: event.clientX, y: event.clientY });
}

function onPointerMove(event: PointerEvent) {
  const previous = pointers.get(event.pointerId);
  if (!previous) return;
  const dx = event.clientX - previous.x;
  const dy = event.clientY - previous.y;
  draggedDistance += Math.abs(dx) + Math.abs(dy);
  pointers.set(event.pointerId, { x: event.clientX, y: event.clientY });
  wake();
  if (isOutside() || isFlying()) return;
  const sensitivity = event.pointerType === 'touch' ? TOUCH_SENSITIVITY : MOUSE_SENSITIVITY;
  const radiansPerPixel = THREE.MathUtils.degToRad(camera.fov) / viewport.height;
  turnBy(dx * radiansPerPixel * sensitivity, dy * radiansPerPixel * sensitivity);
  if (draggedDistance > DRAG_THRESHOLD) walker.finalLook = null;
}

function onPointerEnd(event: PointerEvent) {
  const wasTracked = pointers.delete(event.pointerId);
  const wasTap = event.type === 'pointerup' && draggedDistance <= DRAG_THRESHOLD;
  if (wasTracked && wasTap && !usedSeveralFingers && !isFlying())
    handleTap(event.clientX, event.clientY);
}

function onWheel(event: WheelEvent) {
  if (state.mode !== 'walk') return;
  event.preventDefault();
  pushForward(-event.deltaY * WHEEL_SPEED);
  wake();
}

export function setUpPointer() {
  canvas.addEventListener('pointerdown', onPointerDown);
  canvas.addEventListener('pointermove', onPointerMove);
  canvas.addEventListener('pointerup', onPointerEnd);
  canvas.addEventListener('pointercancel', onPointerEnd);
  canvas.addEventListener('wheel', onWheel, { passive: false });
}
