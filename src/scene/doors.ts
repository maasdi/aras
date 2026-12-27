import { Matrix4, type Vector3 } from 'three';
import { prefersReducedMotion } from '../config/quality.ts';
import { rememberChoice } from '../saved-choices.ts';
import { doorsClosedAtStart } from '../state.ts';
import type { DoorDefinition, DoorId } from '../types.ts';
import type { HomeMesh } from './home.ts';

const SECONDS_TO_MOVE = 0.8;
const OPENS_AT_DISTANCE = 0.9;
const LOOK_AHEAD_STEP = 0.05;
const DOOR_MARGIN = 0.05;

interface Door {
  definition: DoorDefinition;
  parts: { mesh: HomeMesh; whenOpen: Matrix4 }[];
}

interface DoorPosition {
  isClosed: boolean;
  closedShare: number;
}

let doors: Door[] = [];
const positions = new Map<DoorId, DoorPosition>(
  doorsClosedAtStart.map((id) => [id, { isClosed: true, closedShare: 1 }]),
);
const openPlaces = new WeakMap<HomeMesh, Matrix4>();
let onDoorChange = () => {};

const smooth = (amount: number) => amount * amount * (3 - 2 * amount);

function positionOf(id: DoorId): DoorPosition {
  const position = positions.get(id) ?? { isClosed: false, closedShare: 0 };
  positions.set(id, position);
  return position;
}

// The plan has y pointing north, which is -z in the 3D scene.
function movement({ pivot, turn, slide }: DoorDefinition, share: number) {
  const [x, y] = pivot;
  return new Matrix4()
    .makeTranslation(x + slide[0] * share, 0, -y - slide[1] * share)
    .multiply(new Matrix4().makeRotationY(turn * share))
    .multiply(new Matrix4().makeTranslation(-x, 0, y));
}

function placeDoor({ definition, parts }: Door) {
  const move = movement(definition, smooth(positionOf(definition.name).closedShare));
  for (const { mesh, whenOpen } of parts) {
    mesh.matrix.multiplyMatrices(move, whenOpen);
    mesh.matrixWorld.copy(mesh.matrix);
  }
}

function openPlaceOf(mesh: HomeMesh) {
  const place = openPlaces.get(mesh) ?? mesh.matrix.clone();
  openPlaces.set(mesh, place);
  return place;
}

/** Doors keep their position when the design changes. */
export function attachDoors(definitions: DoorDefinition[], meshes: HomeMesh[]) {
  doors = definitions.map((definition) => ({
    definition,
    parts: meshes
      .filter((mesh) => mesh.userData.door === definition.name)
      .map((mesh) => ({ mesh, whenOpen: openPlaceOf(mesh) })),
  }));
  doors.forEach(placeDoor);
}

export function whenDoorsChange(listener: () => void) {
  onDoorChange = listener;
}

export const areAllDoorsOpen = () =>
  doors.every(({ definition }) => !positionOf(definition.name).isClosed);

const closedDoors = () => [...positions].filter(([, { isClosed }]) => isClosed).map(([id]) => id);

function setDoorClosed(id: DoorId, isClosed: boolean) {
  const position = positionOf(id);
  if (position.isClosed === isClosed) return;
  position.isClosed = isClosed;
  rememberChoice({ closedDoors: closedDoors() });
  onDoorChange();
}

export const toggleDoor = (id: DoorId) => setDoorClosed(id, !positionOf(id).isClosed);

export function setAllDoorsClosed(isClosed: boolean) {
  for (const { definition } of doors) setDoorClosed(definition.name, isClosed);
}

function isInDoorway(
  { closed_box: [minX, minY, maxX, maxY] }: DoorDefinition,
  x: number,
  y: number,
) {
  return (
    x > minX - DOOR_MARGIN &&
    x < maxX + DOOR_MARGIN &&
    y > minY - DOOR_MARGIN &&
    y < maxY + DOOR_MARGIN
  );
}

/** A closed door opens by itself for someone who walks towards it. */
export function openDoorAhead(from: Vector3, towards: Vector3) {
  const direction = towards.clone().sub(from).setY(0).normalize();
  for (const { definition } of doors) {
    if (!positionOf(definition.name).isClosed) continue;
    for (let ahead = 0; ahead <= OPENS_AT_DISTANCE; ahead += LOOK_AHEAD_STEP) {
      const x = from.x + direction.x * ahead;
      const y = -(from.z + direction.z * ahead);
      if (isInDoorway(definition, x, y)) setDoorClosed(definition.name, false);
    }
  }
}

export function advanceDoors(seconds: number) {
  let isMoving = false;
  for (const door of doors) {
    const position = positionOf(door.definition.name);
    const target = position.isClosed ? 1 : 0;
    const remaining = target - position.closedShare;
    if (!remaining) continue;
    const step = prefersReducedMotion ? 1 : seconds / SECONDS_TO_MOVE;
    position.closedShare =
      Math.abs(remaining) <= step ? target : position.closedShare + Math.sign(remaining) * step;
    placeDoor(door);
    isMoving = true;
  }
  return isMoving;
}
