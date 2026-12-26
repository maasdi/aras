import type { Group, Texture } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DEFAULT_DESIGN, DESIGNS } from '../config/designs.ts';
import { quality } from '../config/quality.ts';
import { assetPaths, download, downloadJson } from '../loading/downloads.ts';
import { loadTexture } from '../loading/textures.ts';
import { provideTextures } from '../rendering/materials.ts';
import type {
  Collider,
  DesignId,
  LightmapPair,
  MaterialDefinition,
  Rgb,
  SceneFile,
} from '../types.ts';
import { type FacadeWall, buildFacade } from './facade.ts';
import { setOutsideViews } from './surroundings.ts';

const BATHROOM_FOLDER = 'bathroom';

export interface LoadedModel {
  model: Group;
  materials: Record<string, MaterialDefinition>;
  colliders: Collider[];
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
    return new GLTFLoader().parseAsync(await file.arrayBuffer(), '');
  };
  const [{ scene }, { mats, col }] = await Promise.all([
    loadScene(),
    downloadJson<SceneFile>(`${folder}/scene.json`),
  ]);
  return { model: scene, materials: mats, colliders: col };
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
  const loadView = (name: string) =>
    loadTexture(`surroundings/${name}.webp`, { maxSize: quality.panoramaSize });
  const [day, evening, walls] = await Promise.all([
    loadView('day'),
    loadView('evening'),
    downloadJson<FacadeWall[]>('surroundings/facade.json'),
  ]);
  setOutsideViews({ day, evening });
  buildFacade(walls);
}

export async function fetchFirstVisit() {
  const [textures, averageColors] = await Promise.all([
    fetchSurfaceTextures(),
    downloadJson<Record<string, Rgb>>('textures/average-colors.json'),
    fetchSurroundings(),
    fetchBathroom(),
    fetchDesign(DEFAULT_DESIGN),
  ]);
  provideTextures(textures, averageColors);
}
