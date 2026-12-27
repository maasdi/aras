import * as THREE from 'three';
import { quality } from '../config/quality.ts';
import type { RoomId } from '../types.ts';
import { PlanarReflection } from './planar-reflection.ts';
import { camera } from './stage.ts';

export type MirrorId = 'master' | 'dressing' | 'bath1' | 'bath2' | 'main';
type Direction = [x: number, y: number, z: number];

const STRAIGHT_ENOUGH = 0.95;
const MAIN_ROOMS: RoomId[] = ['living', 'dining', 'kitchen', 'entry', 'hall'];
const ROOMS_WITHOUT_GLOSSY_FLOOR: RoomId[] = ['bath1', 'bath2', 'balcony'];

const MIRROR_FACING: Record<MirrorId, Direction> = {
  master: [-1, 0, 0],
  dressing: [1, 0, 0],
  bath1: [0, 0, -1],
  bath2: [-1, 0, 0],
  main: [1, 0, 0],
};

const SEEN_FROM: Record<MirrorId, RoomId[]> = {
  master: ['master', 'hall'],
  dressing: ['master'],
  bath1: ['bath1', 'master'],
  bath2: ['bath2'],
  main: MAIN_ROOMS,
};

export const floorReflection = new PlanarReflection(
  new THREE.Vector3(0, 0, 0),
  new THREE.Vector3(0, 1, 0),
  quality.floorReflectionScale,
);
export const mirrorReflections: Partial<Record<MirrorId, PlanarReflection>> = {};
export const isMirrorId = (id: string): id is MirrorId => id in MIRROR_FACING;

export const mirrorIdFor = (material: string, room: string) =>
  material === 'tallmirror' ? 'dressing' : room;

const frustum = new THREE.Frustum();
const viewProjection = new THREE.Matrix4();
const glassOf = new WeakMap<THREE.Mesh, THREE.Triangle>();

const allReflections = () => [floorReflection, ...Object.values(mirrorReflections)];

export function createMirrorReflection(id: string): PlanarReflection | null {
  if (!isMirrorId(id) || mirrorReflections[id]) return null;
  const facing = new THREE.Vector3(...MIRROR_FACING[id]);
  const reflection = new PlanarReflection(new THREE.Vector3(), facing, quality.mirrorScale);
  mirrorReflections[id] = reflection;
  return reflection;
}

export function resizeReflections(width: number, height: number) {
  for (const reflection of allReflections()) reflection.resize(width, height);
}

export function turnReflectionsOff() {
  for (const reflection of allReflections()) reflection.setActive(false);
}

export const activeMirrorCameras = () =>
  Object.values(mirrorReflections)
    .filter(({ isActive }) => isActive)
    .map((reflection) => reflection.camera);

function renderWithout(meshes: THREE.Mesh[], reflection: PlanarReflection) {
  for (const mesh of meshes) mesh.visible = false;
  const rendered = reflection.render(camera);
  for (const mesh of meshes) mesh.visible = true;
  return rendered;
}

function findGlass(mesh: THREE.Mesh, facing: THREE.Vector3) {
  const positions = mesh.geometry.getAttribute('position');
  const corners =
    mesh.geometry.index?.array ?? Array.from({ length: positions.count }, (_, i) => i);
  const glass = new THREE.Triangle();
  const triangle = new THREE.Triangle();
  const normal = new THREE.Vector3();
  let largestArea = 0;
  for (let i = 0; i < corners.length; i += 3) {
    triangle.setFromAttributeAndIndices(positions, corners[i], corners[i + 1], corners[i + 2]);
    for (const corner of [triangle.a, triangle.b, triangle.c]) mesh.localToWorld(corner);
    const area = triangle.getArea();
    if (area <= largestArea || triangle.getNormal(normal).dot(facing) < STRAIGHT_ENOUGH) continue;
    largestArea = area;
    glass.copy(triangle);
  }
  return glass;
}

function moveToGlass(mesh: THREE.Mesh, id: MirrorId, { point, normal }: PlanarReflection) {
  let glass = glassOf.get(mesh);
  if (!glass) {
    glass = findGlass(mesh, new THREE.Vector3(...MIRROR_FACING[id]));
    glassOf.set(mesh, glass);
  }
  point.copy(glass.a);
  glass.getNormal(normal);
}

function isMirrorInView(mesh: THREE.Mesh, mirrorId: MirrorId, viewerRoom?: RoomId) {
  if (!mesh.visible || !viewerRoom || !SEEN_FROM[mirrorId].includes(viewerRoom)) return false;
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
  }: { glossyFloor: THREE.Mesh[]; mirrors: Partial<Record<MirrorId, THREE.Mesh>> },
) {
  const rendered: PlanarReflection[] = [];
  const showsGlossyFloor = !viewerRoom || !ROOMS_WITHOUT_GLOSSY_FLOOR.includes(viewerRoom);
  if (showsGlossyFloor && renderWithout(glossyFloor, floorReflection))
    rendered.push(floorReflection);
  for (const id of Object.keys(mirrorReflections).filter(isMirrorId)) {
    const mesh = mirrors[id];
    const reflection = mirrorReflections[id];
    if (!mesh || !reflection || !isMirrorInView(mesh, id, viewerRoom)) continue;
    moveToGlass(mesh, id, reflection);
    if (renderWithout([mesh], reflection)) rendered.push(reflection);
  }
  for (const reflection of rendered) reflection.setActive(true);
}
