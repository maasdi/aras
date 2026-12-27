import { Frustum, Matrix4, type PerspectiveCamera } from 'three';
import { currentRoom } from '../navigation/walker.ts';
import { activeMirrorCameras } from '../rendering/reflections.ts';
import { camera } from '../rendering/stage.ts';
import { isOutside, state } from '../state.ts';
import type { FanDefinition, FanId, RoomId } from '../types.ts';
import type { HomeMesh } from './home.ts';

const TURNS_PER_SECOND = 1.4;
const SECONDS_TO_FULL_SPEED = 2;

const SEEN_FROM: Record<FanId, RoomId[]> = {
  living: ['living', 'dining', 'kitchen', 'entry', 'hall', 'balcony'],
  master: ['master', 'hall', 'bath1'],
  bed2: ['bed2', 'hall'],
};

interface Fan {
  definition: FanDefinition;
  blades: { mesh: HomeMesh; atRest: Matrix4 }[];
}

let fans: Fan[] = [];
let speed = 0;
let angle = 0;
const restingPlaces = new WeakMap<HomeMesh, Matrix4>();
const frustum = new Frustum();
const viewProjection = new Matrix4();

function restingPlaceOf(mesh: HomeMesh) {
  const place = restingPlaces.get(mesh) ?? mesh.matrix.clone();
  restingPlaces.set(mesh, place);
  return place;
}

// The plan has y pointing north, which is -z in the 3D scene.
function turnFan({ definition, blades }: Fan) {
  const [x, y] = definition.centre;
  const turn = new Matrix4()
    .makeTranslation(x, 0, -y)
    .multiply(new Matrix4().makeRotationY(angle))
    .multiply(new Matrix4().makeTranslation(-x, 0, y));
  for (const { mesh, atRest } of blades) {
    mesh.matrix.multiplyMatrices(turn, atRest);
    mesh.matrixWorld.copy(mesh.matrix);
  }
}

export function attachFans(definitions: FanDefinition[], meshes: HomeMesh[]) {
  fans = definitions.map((definition) => ({
    definition,
    blades: meshes
      .filter((mesh) => mesh.userData.fan === definition.name)
      .map((mesh) => ({ mesh, atRest: restingPlaceOf(mesh) })),
  }));
  fans.forEach(turnFan);
}

export const areFansAvailable = () => fans.length > 0 && state.furnitureIn;

function canSee(viewer: PerspectiveCamera, { blades }: Fan) {
  viewProjection.multiplyMatrices(viewer.projectionMatrix, viewer.matrixWorldInverse);
  frustum.setFromProjectionMatrix(viewProjection);
  return blades.some(({ mesh }) => frustum.intersectsObject(mesh));
}

function isAnyFanInView() {
  const room = currentRoom()?.id;
  if (!room) return false;
  const viewers = [camera, ...activeMirrorCameras()];
  return fans.some(
    (fan) =>
      SEEN_FROM[fan.definition.name].includes(room) &&
      viewers.some((viewer) => canSee(viewer, fan)),
  );
}

/** Turns the blades and tells whether someone can see them move. */
export function advanceFans(seconds: number) {
  if (isOutside() || !areFansAvailable()) return false;
  const change = seconds / SECONDS_TO_FULL_SPEED;
  speed = state.fansOn ? Math.min(1, speed + change) : Math.max(0, speed - change);
  if (!speed) return false;
  angle = (angle + speed * TURNS_PER_SECOND * 2 * Math.PI * seconds) % (2 * Math.PI);
  fans.forEach(turnFan);
  return isAnyFanInView();
}
