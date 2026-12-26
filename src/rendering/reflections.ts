import * as THREE from 'three';
import { planToWorld } from '../config/plan.ts';
import { quality } from '../config/quality.ts';
import type { PlanPointWithHeight, RoomId } from '../types.ts';
import { PlanarReflection } from './planar-reflection.ts';
import { camera } from './stage.ts';

export type MirrorRoom = 'master' | 'bath1' | 'bath2' | 'main';
type Direction = [x: number, y: number, z: number];

interface MirrorPlacement {
  edge: PlanPointWithHeight;
  offset: Direction;
  facing: Direction;
}

const MAIN_ROOMS: RoomId[] = ['living', 'dining', 'kitchen', 'entry', 'hall'];
const ROOMS_WITHOUT_GLOSSY_FLOOR: RoomId[] = ['bath1', 'bath2', 'balcony'];

const MIRRORS: Record<MirrorRoom, MirrorPlacement> = {
  master: { edge: [1421, 780, 1.3], offset: [-0.079, 0, 0], facing: [-1, 0, 0] },
  bath1: { edge: [1130, 1181, 1.5], offset: [0, 0, -0.034], facing: [0, 0, -1] },
  bath2: { edge: [1057, 905, 1.5], offset: [-0.0465, 0, 0], facing: [-1, 0, 0] },
  main: { edge: [301, 1215, 1.5], offset: [0.122, 0, 0], facing: [1, 0, 0] },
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
export const isMirrorRoom = (room: string): room is MirrorRoom => room in MIRRORS;

const frustum = new THREE.Frustum();
const viewProjection = new THREE.Matrix4();

const allReflections = () => [floorReflection, ...Object.values(mirrorReflections)];

export function createMirrorReflection(room: string): PlanarReflection | null {
  if (!isMirrorRoom(room) || mirrorReflections[room]) return null;
  const { edge, offset, facing } = MIRRORS[room];
  const point = planToWorld(...edge).add(new THREE.Vector3(...offset));
  const reflection = new PlanarReflection(point, new THREE.Vector3(...facing), quality.mirrorScale);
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
    if (renderWithout([mesh], reflection)) rendered.push(reflection);
  }
  for (const reflection of rendered) reflection.setActive(true);
}
