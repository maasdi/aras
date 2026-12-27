import * as THREE from 'three';
import { DESIGN_IDS } from '../config/designs.ts';
import { planToWorld } from '../config/plan.ts';
import { isGraphicsCardWeak } from '../loading/textures.ts';
import { useLightmaps } from '../rendering/lightmaps.ts';
import { type HomeMaterial, getMaterial } from '../rendering/materials.ts';
import {
  type MirrorId,
  isMirrorId,
  mirrorIdFor,
  mirrorReflections,
} from '../rendering/reflections.ts';
import { scene } from '../rendering/stage.ts';
import { state } from '../state.ts';
import type { Collider, DesignId, DoorId, FanId, MaterialDefinition, MeshGroup } from '../types.ts';
import { attachDoors } from './doors.ts';
import { attachFans } from './fans.ts';
import {
  fetchEmptyRoomLightmaps,
  loadedDesign,
  loadedDesigns,
  sharedBathroom,
} from './home-files.ts';

interface MeshInfo {
  name: string;
  room: string;
  group: MeshGroup;
  isShared: boolean;
  movable: boolean;
  door?: DoorId;
  fan?: FanId;
}

type ModelMesh = THREE.Mesh<THREE.BufferGeometry, THREE.Material>;
export type HomeMesh = THREE.Mesh<THREE.BufferGeometry, HomeMaterial> & { userData: MeshInfo };

interface HomeParts {
  all: HomeMesh[];
  ceilings: HomeMesh[];
  wallTops: HomeMesh[];
  downlights: HomeMesh[];
  movable: HomeMesh[];
  glossyFloor: HomeMesh[];
  mirrors: Partial<Record<MirrorId, HomeMesh>>;
}

interface Home {
  parts: HomeParts;
  pickable: HomeMesh[];
  colliders: Collider[];
}

const SHARED_BATHROOM = { left: 850, top: 853, right: 1068, bottom: 1190 };
const DOOR_TAG = 'door-';
const FAN_TAG = 'fan-';
const RENDER_ORDER: Record<string, number | undefined> = { sheer: 1, glass: 2 };

const emptyHome = (): Home => ({
  parts: {
    all: [],
    ceilings: [],
    wallTops: [],
    downlights: [],
    movable: [],
    glossyFloor: [],
    mirrors: {},
  },
  pickable: [],
  colliders: [],
});

export const home = emptyHome();
const builtHomes: Partial<Record<DesignId, Home>> = {};

function isInSharedBathroom([minX, minY, maxX, maxY]: Collider) {
  const { left, top, right, bottom } = SHARED_BATHROOM;
  const from = planToWorld(left, bottom);
  const to = planToWorld(right, top);
  const x = (minX + maxX) / 2;
  const z = -(minY + maxY) / 2;
  return x > from.x && x < to.x && z < from.z && z > to.z;
}

function groupOf(node: THREE.Object3D): MeshGroup {
  if (node.name.startsWith('fixed_')) return 'fixed';
  if (node.name.startsWith('loose_')) return 'loose';
  if (!node.parent) throw new Error('A mesh is outside the fixed and loose groups');
  return groupOf(node.parent);
}

const nameInTag = (tags: string[], prefix: string) =>
  tags.find((tag) => tag.startsWith(prefix))?.slice(prefix.length);

// Model materials are named "material|room|tags"; tags mark kitchen units, shared bathroom parts, doors and fans.
function describeMesh(source: ModelMesh): MeshInfo {
  const [name, room, ...tags] = source.material.name.split('|');
  const isKitchen = tags.includes('kit');
  const sharedGroup = (['fixed', 'loose'] as const).find((group) => tags.includes(group));
  const group = sharedGroup ?? groupOf(source);
  return {
    name,
    room,
    group,
    isShared: Boolean(sharedGroup),
    movable: isKitchen || group === 'loose',
    door: nameInTag(tags, DOOR_TAG) as DoorId | undefined,
    fan: nameInTag(tags, FAN_TAG) as FanId | undefined,
  };
}

function createMesh(source: ModelMesh, info: MeshInfo, definition: MaterialDefinition): HomeMesh {
  const lightmapGroup = info.isShared ? 'bathroom' : info.group;
  const material = getMaterial(info.name, info.room, lightmapGroup, definition);
  const mesh = new THREE.Mesh(source.geometry, material);
  mesh.applyMatrix4(source.matrixWorld);
  mesh.updateMatrixWorld();
  mesh.matrixAutoUpdate = false;
  mesh.renderOrder = RENDER_ORDER[info.name] ?? RENDER_ORDER[definition.kind] ?? 0;
  return Object.assign(mesh, { userData: info });
}

function sortPart(parts: HomeParts, mesh: HomeMesh) {
  const { name, room, movable } = mesh.userData;
  const listByName: Record<string, HomeMesh[] | undefined> = {
    ceil: parts.ceilings,
    cap: parts.wallTops,
    down: parts.downlights,
    tile: parts.glossyFloor,
  };
  parts.all.push(mesh);
  listByName[name]?.push(mesh);
  if (movable) parts.movable.push(mesh);
  const mirrorId = mirrorIdFor(name, room);
  if (name.endsWith('mirror') && isMirrorId(mirrorId) && mirrorReflections[mirrorId])
    parts.mirrors[mirrorId] = mesh;
}

function meshesIn(model: THREE.Object3D) {
  const meshes: ModelMesh[] = [];
  model.updateMatrixWorld(true);
  model.traverse((node) => {
    if (node instanceof THREE.Mesh) meshes.push(node);
  });
  return meshes;
}

function buildHome(id: DesignId): Home {
  const design = loadedDesign(id);
  const bathroom = sharedBathroom();
  const built = emptyHome();
  const openDoors = design.doors.map(({ open_box }): Collider => [...open_box, 'fixed']);
  built.colliders = [
    ...openDoors,
    ...design.colliders.filter((collider) => !isInSharedBathroom(collider)),
    ...bathroom.colliders,
  ];
  for (const source of [...meshesIn(design.model), ...meshesIn(bathroom.model)]) {
    const info = describeMesh(source);
    if (info.room === 'bath2' && !info.isShared) continue;
    const { materials } = info.isShared ? bathroom : design;
    const definition = materials[info.name];
    const mesh = createMesh(source, info, definition);
    sortPart(built.parts, mesh);
    if (info.door || !['glass', 'cap'].includes(definition.kind)) built.pickable.push(mesh);
  }
  return built;
}

function freeOtherDesigns(currentId: DesignId) {
  for (const id of DESIGN_IDS) {
    const design = loadedDesigns[id];
    if (id === currentId || !design?.lightmaps) continue;
    for (const { day, lamps } of Object.values(design.lightmaps)) {
      day.dispose();
      lamps.dispose();
    }
    design.lightmaps = null;
  }
}

export function updateLightmaps() {
  const { fixed, loose, empty } = loadedDesign(state.design).lightmaps;
  const { furnished, empty: emptyBathroom } = sharedBathroom().lightmaps;
  useLightmaps('fixed', state.furnitureIn ? fixed : (empty ?? fixed));
  useLightmaps('loose', loose);
  useLightmaps('bathroom', state.furnitureIn ? furnished : (emptyBathroom ?? furnished));
}

export async function showDesign(id: DesignId) {
  const built = (builtHomes[id] ??= buildHome(id));
  if (!state.furnitureIn) await fetchEmptyRoomLightmaps(id);
  scene.remove(...home.parts.all);
  Object.assign(home, built);
  attachDoors(loadedDesign(id).doors, home.parts.all);
  attachFans(loadedDesign(id).fans, home.parts.all);
  scene.add(...home.parts.all);
  state.design = id;
  updateLightmaps();
  if (isGraphicsCardWeak()) freeOtherDesigns(id);
}
