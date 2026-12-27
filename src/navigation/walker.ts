import type { PerspectiveCamera } from 'three';
import { Vector3 } from 'three';
import { EYE_HEIGHT } from '../config/dimensions.ts';
import { planToWorld } from '../config/plan.ts';
import { prefersReducedMotion } from '../config/quality.ts';
import { findRoom, roomAt, roomInDesign } from '../config/rooms.ts';
import { openDoorAhead } from '../scene/doors.ts';
import { home } from '../scene/home.ts';
import { isOutside, state } from '../state.ts';
import type { Look, PlanPointWithHeight, Room, RoomId } from '../types.ts';
import { anglesTowards, rotationFrom, shortestTurn } from './angles.ts';
import { type Movement, movement } from './movement.ts';
import { WalkGrid } from './walk-grid.ts';

const WALKING_SPEED = 1.9;
const TURNING_SPEED = 1.7;
const MAX_PITCH = 1.35;

interface Visit {
  roomId: RoomId;
  point: Vector3;
}

interface Walker extends Look {
  position: Vector3;
  velocity: Vector3;
  path: Vector3[];
  finalLook: Look | null;
  visited: Visit | null;
}

let grid: WalkGrid;

export const walker: Walker = {
  position: planToWorld(470, 900, EYE_HEIGHT),
  velocity: new Vector3(),
  yaw: 0,
  pitch: 0,
  path: [],
  finalLook: null,
  visited: null,
};

const requestedRoom = (roomId: RoomId) => roomInDesign(findRoom(roomId), state.requestedDesign);
const standingPoint = (room: Room) =>
  grid.nearestStandingPoint(planToWorld(...room.stand, EYE_HEIGHT));

export function rebuildWalkGrid() {
  const obstacles = home.colliders.filter(
    ([, , , , group]) => state.furnitureIn || group !== 'loose',
  );
  grid = new WalkGrid(obstacles, planToWorld(470, 900));
}

export function stopWalking() {
  walker.path = [];
  walker.finalLook = null;
}

export function stepOutOfFurniture() {
  const { x, z } = walker.position;
  if (!grid.isFree(x, z)) walker.position.copy(grid.nearestStandingPoint(walker.position));
  walker.path = [];
}

export function currentRoom() {
  return isOutside() ? null : roomAt(walker.position);
}

export function roomToName() {
  const { visited, position } = walker;
  const isStillThere =
    visited && Math.hypot(position.x - visited.point.x, position.z - visited.point.z) < 0.5;
  return isStillThere ? findRoom(visited.roomId) : roomAt(position);
}

export function placeInRoom(roomId: RoomId) {
  const room = requestedRoom(roomId);
  const point = standingPoint(room);
  walker.visited = { roomId, point };
  walker.position.copy(point);
  Object.assign(walker, anglesTowards(point, planToWorld(...room.lookAt)));
  walker.velocity.set(0, 0, 0);
  stopWalking();
}

export function placeAt(stand: PlanPointWithHeight, lookAt: PlanPointWithHeight) {
  stopWalking();
  walker.position.copy(planToWorld(...stand));
  Object.assign(walker, anglesTowards(walker.position, planToWorld(...lookAt)));
}

export function walkTo(point: Vector3, lookAt: Vector3 | null = null) {
  const destination = grid.nearestStandingPoint(point);
  const finalLook = lookAt && anglesTowards(destination, lookAt);
  if (prefersReducedMotion) {
    stopWalking();
    walker.position.copy(destination);
    Object.assign(walker, finalLook);
    return;
  }
  walker.path = grid.findPath(walker.position, destination);
  walker.finalLook = finalLook;
}

export function walkToRoom(roomId: RoomId) {
  const room = requestedRoom(roomId);
  walker.visited = { roomId, point: standingPoint(room) };
  walkTo(planToWorld(...room.stand, EYE_HEIGHT), planToWorld(...room.lookAt));
}

export function turnBy(yaw: number, pitch: number) {
  walker.yaw += yaw;
  walker.pitch = Math.max(-MAX_PITCH, Math.min(MAX_PITCH, walker.pitch + pitch));
}

export function pushForward(speed: number) {
  walker.path = [];
  walker.velocity.add(
    new Vector3(-Math.sin(walker.yaw), 0, -Math.cos(walker.yaw)).multiplyScalar(speed),
  );
}

export function aimCamera(camera: PerspectiveCamera) {
  camera.position.copy(walker.position);
  camera.quaternion.copy(rotationFrom(walker));
}

function followPath(seconds: number) {
  const { path, finalLook, position } = walker;
  const [next] = path;
  const isLastLeg = path.length === 1;
  const distance = Math.hypot(next.x - position.x, next.z - position.z);
  const speed = Math.min(2.1, 0.7 + distance * 2.2);
  const travelled = Math.min(distance, speed * seconds);
  const directionYaw = Math.atan2(position.x - next.x, position.z - next.z);
  if (distance > 1e-4) {
    openDoorAhead(position, next);
    position.x += ((next.x - position.x) / distance) * travelled;
    position.z += ((next.z - position.z) / distance) * travelled;
  }
  const look = isLastLeg ? finalLook : { yaw: directionYaw, pitch: -0.05 };
  if (look) {
    walker.yaw += shortestTurn(look.yaw - walker.yaw) * Math.min(1, seconds * 3.2);
    walker.pitch += (look.pitch - walker.pitch) * Math.min(1, seconds * 2.5);
  }
  if (distance - travelled < 0.02) path.shift();
}

function settleLook(finalLook: Look, seconds: number) {
  const remaining = shortestTurn(finalLook.yaw - walker.yaw);
  walker.yaw += remaining * Math.min(1, seconds * 4);
  walker.pitch += (finalLook.pitch - walker.pitch) * Math.min(1, seconds * 4);
  if (Math.abs(remaining) < 0.004) walker.finalLook = null;
}

function moveByInput(seconds: number, { forward, sideways }: Movement) {
  const { position, velocity, yaw } = walker;
  const wanted = new Vector3(
    Math.cos(yaw) * sideways - Math.sin(yaw) * forward,
    0,
    -Math.sin(yaw) * sideways - Math.cos(yaw) * forward,
  );
  if (wanted.length() > 1) wanted.normalize();
  velocity.lerp(wanted.multiplyScalar(WALKING_SPEED), 1 - Math.exp(-seconds * 9));
  if (velocity.lengthSq() <= 1e-5) return false;
  if (forward || sideways) openDoorAhead(position, position.clone().add(velocity));
  const nextX = position.x + velocity.x * seconds;
  const nextZ = position.z + velocity.z * seconds;
  if (grid.isFree(nextX, position.z)) position.x = nextX;
  if (grid.isFree(position.x, nextZ)) position.z = nextZ;
  return true;
}

export function advanceWalker(seconds: number) {
  const input = movement();
  let active = false;
  if (input.turn) {
    walker.yaw += input.turn * TURNING_SPEED * seconds;
    active = true;
  }
  if (walker.path.length) {
    followPath(seconds);
    active = true;
  } else if (walker.finalLook) {
    settleLook(walker.finalLook, seconds);
    active = true;
  }
  return moveByInput(seconds, input) || active;
}
