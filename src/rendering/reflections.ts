import * as THREE from 'three';
import { quality } from '../config/quality.ts';
import type { RoomId } from '../types.ts';
import { PlanarReflection } from './planar-reflection.ts';
import { camera } from './stage.ts';

export type MirrorRoom = 'master' | 'bath1' | 'bath2' | 'main';
type Direction = [x: number, y: number, z: number];

const MAIN_ROOMS: RoomId[] = ['living', 'dining', 'kitchen', 'entry', 'hall'];
const ROOMS_WITHOUT_GLOSSY_FLOOR: RoomId[] = ['bath1', 'bath2', 'balcony'];

const MIRROR_FACING: Record<MirrorRoom, Direction> = {
  master: [-1, 0, 0],
  bath1: [0, 0, -1],
  bath2: [-1, 0, 0],
  main: [1, 0, 0],
};

const SEEN_FROM: Record<MirrorRoom, RoomId[]> = {
  master: ['master', 'hall'],
  bath1: ['bath1', 'master'],
  bath2: ['bath2'],
  main: MAIN_ROOMS,
};

export const floorReflection = new PlanarReflection(
  new THREE.Vector3(0, 0, 0),
  new THREE.Vector3(0, 1, 0),
  quality.floorReflectionScale,
);
export const mirrorReflections: Partial<Record<MirrorRoom, PlanarReflection>> = {};
export const isMirrorRoom = (room: string): room is MirrorRoom => room in MIRROR_FACING;

const frustum = new THREE.Frustum();
const viewProjection = new THREE.Matrix4();
const bounds = new THREE.Box3();

const allReflections = () => [floorReflection, ...Object.values(mirrorReflections)];

export function createMirrorReflection(room: string): PlanarReflection | null {
  if (!isMirrorRoom(room) || mirrorReflections[room]) return null;
  const facing = new THREE.Vector3(...MIRROR_FACING[room]);
  const reflection = new PlanarReflection(new THREE.Vector3(), facing, quality.mirrorScale);
  mirrorReflections[room] = reflection;
  return reflection;
}

export function resizeReflections(width: number, height: number) {
  for (const reflection of allReflections()) reflection.resize(width, height);
}

export function turnReflectionsOff() {
  for (const reflection of allReflections()) reflection.setActive(false);
}

function renderWithout(meshes: THREE.Mesh[], reflection: PlanarReflection) {
  for (const mesh of meshes) mesh.visible = false;
  const rendered = reflection.render(camera);
  for (const mesh of meshes) mesh.visible = true;
  return rendered;
}

function moveToFrontOf(mesh: THREE.Mesh, { point, normal }: PlanarReflection) {
  bounds.setFromObject(mesh);
  const isTowardsMaximum = normal.x + normal.y + normal.z > 0;
  point.copy(isTowardsMaximum ? bounds.max : bounds.min);
}

function isMirrorInView(mesh: THREE.Mesh, mirrorRoom: MirrorRoom, viewerRoom?: RoomId) {
  if (!mesh.visible || !viewerRoom || !SEEN_FROM[mirrorRoom].includes(viewerRoom)) return false;
  viewProjection.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
  frustum.setFromProjectionMatrix(viewProjection);
  if (!mesh.geometry.boundingSphere) mesh.geometry.computeBoundingSphere();
  return frustum.intersectsObject(mesh);
}

export function renderReflections(
  viewerRoom: RoomId | undefined,
  {
    glossyFloor,
    mirrors,
  }: { glossyFloor: THREE.Mesh[]; mirrors: Partial<Record<MirrorRoom, THREE.Mesh>> },
) {
  const rendered: PlanarReflection[] = [];
  const showsGlossyFloor = !viewerRoom || !ROOMS_WITHOUT_GLOSSY_FLOOR.includes(viewerRoom);
  if (showsGlossyFloor && renderWithout(glossyFloor, floorReflection))
    rendered.push(floorReflection);
  for (const room of Object.keys(mirrorReflections).filter(isMirrorRoom)) {
    const mesh = mirrors[room];
    const reflection = mirrorReflections[room];
    if (!mesh || !reflection || !isMirrorInView(mesh, room, viewerRoom)) continue;
    moveToFrontOf(mesh, reflection);
    if (renderWithout([mesh], reflection)) rendered.push(reflection);
  }
  for (const reflection of rendered) reflection.setActive(true);
}
