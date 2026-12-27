import type { Group, Texture } from 'three';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { daylightAt } from '../config/daylight.ts';
import { DESIGNS } from '../config/designs.ts';
import { quality } from '../config/quality.ts';
import { DAY_VIEW, assetPaths, download, downloadJson } from '../loading/downloads.ts';
import { loadTexture } from '../loading/textures.ts';
import { provideTextures } from '../rendering/materials.ts';
import { state } from '../state.ts';
import type {
  Collider,
  DesignId,
  DoorDefinition,
  FanDefinition,
  LightmapPair,
  MaterialDefinition,
  Rgb,
  SceneFile,
} from '../types.ts';
import { type FacadeWall, buildFacade } from './facade.ts';
import { setDayView, setEveningView } from './surroundings.ts';

const BATHROOM_FOLDER = 'bathroom';

const modelLoader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);

export interface LoadedModel {
  model: Group;
  materials: Record<string, MaterialDefinition>;
  colliders: Collider[];
  doors: DoorDefinition[];
  fans: FanDefinition[];
}

export interface LoadedBathroom extends LoadedModel {
  lightmaps: { furnished: LightmapPair; empty?: LightmapPair };
}

interface DesignLightmaps {
  fixed: LightmapPair;
  loose: LightmapPair;
  empty?: LightmapPair;
}

interface LoadedDesign extends LoadedModel {
  lightmaps: DesignLightmaps | null;
  movie?: Texture;
}

export const loadedDesigns: Partial<Record<DesignId, LoadedDesign>> = {};
let loadedBathroom: LoadedBathroom | undefined;

export function sharedBathroom(): LoadedBathroom {
  if (!loadedBathroom) throw new Error('The bathroom is not loaded yet');
  return loadedBathroom;
}

export function loadedDesign(id: DesignId): LoadedDesign & { lightmaps: DesignLightmaps } {
  const design = loadedDesigns[id];
  if (!design?.lightmaps) throw new Error(`${id} is not loaded yet`);
  return design as LoadedDesign & { lightmaps: DesignLightmaps };
}

export const isDesignReady = (id: DesignId) => Boolean(loadedDesigns[id]?.lightmaps);
export const areEmptyRoomsReady = (id: DesignId) => Boolean(loadedDesigns[id]?.lightmaps?.empty);

function loadLightmap(folder: string, name: string, counted: boolean) {
  return loadTexture(`${folder}/lightmaps/${name}.webp`, {
    maxSize: quality.lightmapSize,
    mipmaps: quality.lightmapMipmaps,
    counted,
  });
}

// Loaded one after another to keep memory low on phones.
async function loadLightmapPair(folder: string, name: string, { counted = true } = {}) {
  const day = await loadLightmap(folder, `${name}-day`, counted);
  const lamps = await loadLightmap(folder, `${name}-lamps`, counted);
  return { day, lamps };
}

async function loadModel(folder: string): Promise<LoadedModel> {
  const loadScene = async () => {
    const file = await download(`${folder}/home.glb`);
    return modelLoader.parseAsync(await file.arrayBuffer(), '');
  };
  const [{ scene }, { mats, col, doors, fans }] = await Promise.all([
    loadScene(),
    downloadJson<SceneFile>(`${folder}/scene.json`),
  ]);
  return { model: scene, materials: mats, colliders: col, doors, fans };
}

async function loadMovie(path?: string) {
  if (!path) return undefined;
  const movie = await loadTexture(path, { repeat: true });
  movie.repeat.set(1, -1);
  movie.offset.set(0, 1);
  return movie;
}

async function loadDesignLightmaps(folder: string): Promise<DesignLightmaps> {
  const fixed = await loadLightmapPair(folder, 'fixed');
  const loose = await loadLightmapPair(folder, 'loose');
  return { fixed, loose };
}

export async function fetchDesign(id: DesignId) {
  const { folder, movie: moviePath } = DESIGNS[id];
  const design = loadedDesigns[id];
  if (design) {
    design.lightmaps = await loadDesignLightmaps(folder);
    return;
  }
  const [model, lightmaps, movie] = await Promise.all([
    loadModel(folder),
    loadDesignLightmaps(folder),
    loadMovie(moviePath),
  ]);
  loadedDesigns[id] = { ...model, lightmaps, movie };
}

export async function fetchEmptyRoomLightmaps(id: DesignId) {
  const { lightmaps } = loadedDesign(id);
  const bathroom = sharedBathroom();
  const loadEmpty = (folder: string) => loadLightmapPair(folder, 'empty', { counted: false });
  [lightmaps.empty, bathroom.lightmaps.empty] = await Promise.all([
    lightmaps.empty ?? loadEmpty(DESIGNS[id].folder),
    bathroom.lightmaps.empty ?? loadEmpty(BATHROOM_FOLDER),
  ]);
}

async function fetchBathroom() {
  const [model, furnished] = await Promise.all([
    loadModel(BATHROOM_FOLDER),
    loadLightmapPair(BATHROOM_FOLDER, 'furnished'),
  ]);
  loadedBathroom = { ...model, lightmaps: { furnished } };
}

async function fetchSurfaceTextures() {
  const paths = assetPaths.filter((path) => /^textures\/.*\.webp$/.test(path));
  const loaded = await Promise.all(
    paths.map(async (path): Promise<[string, Texture]> => [
      path.replace(/^textures\/|\.webp$/g, ''),
      await loadTexture(path, {
        srgb: !path.endsWith('-normal.webp'),
        repeat: true,
        maxSize: quality.textureSize,
      }),
    ]),
  );
  return Object.fromEntries(loaded);
}

async function fetchSurroundings() {
  const [evening, walls] = await Promise.all([
    loadTexture('surroundings/evening.webp', { maxSize: quality.panoramaSize }),
    downloadJson<FacadeWall[]>('surroundings/facade.json'),
  ]);
  setEveningView(evening);
  buildFacade(walls);
}

let hasDayView = false;
export const isDayViewReady = () => hasDayView;

const isDaytime = () => daylightAt(state.hour).evening < 1;

// The home usually opens at sunset, so the view by day can come later.
export async function fetchDayView() {
  setDayView(await loadTexture(DAY_VIEW, { maxSize: quality.panoramaSize, counted: false }));
  hasDayView = true;
}

export async function fetchFirstVisit() {
  const [textures, averageColors] = await Promise.all([
    fetchSurfaceTextures(),
    downloadJson<Record<string, Rgb>>('textures/average-colors.json'),
    fetchSurroundings(),
    fetchBathroom(),
    fetchDesign(state.design),
    isDaytime() && fetchDayView(),
  ]);
  provideTextures(textures, averageColors);
}
