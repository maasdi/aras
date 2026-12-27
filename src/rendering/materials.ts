import * as THREE from 'three';
import { planToWorld } from '../config/plan.ts';
import { REFLECTION_ZONES, type ZoneId, zoneFor } from '../config/reflection-zones.ts';
import type { MaterialDefinition, MaterialKind, Rgb } from '../types.ts';
import { type LightmapGroup, daylightColor, lampStrength, lightmapSlots } from './lightmaps.ts';
import type { PlanarReflection } from './planar-reflection.ts';
import { createMirrorReflection, floorReflection, mirrorIdFor } from './reflections.ts';
import { addToFragmentShader, addToVertexShader } from './shaders/room-lighting.ts';

export type HomeMaterial = THREE.MeshStandardMaterial | THREE.MeshBasicMaterial;

interface RoomLighting {
  zone: ZoneId;
  lightmapGroup: LightmapGroup | null;
  planar?: PlanarReflection | null;
  isFloor?: boolean;
  speckleAmount?: number;
}

const KINDS_WITHOUT_LIGHTMAP: MaterialKind[] = ['glass', 'frost', 'mirror', 'probe', 'sheer'];
export const WALL_TOP_COLOR = '#e0bf9c';

const materials = new Map<string, HomeMaterial>();
const materialsByZone: Partial<Record<ZoneId, THREE.MeshStandardMaterial[]>> = {};
let textures: Record<string, THREE.Texture> = {};
let averageColors: Record<string, Rgb> = {};

const fromRgb = ([red, green, blue]: Rgb) =>
  new THREE.Color().setRGB(red / 255, green / 255, blue / 255, THREE.SRGBColorSpace);

export function provideTextures(
  loadedTextures: Record<string, THREE.Texture>,
  loadedAverageColors: Record<string, Rgb>,
) {
  textures = loadedTextures;
  averageColors = loadedAverageColors;
}

export const materialsInZone = (zone: ZoneId) => materialsByZone[zone] ?? [];

function zoneUniforms(zone: ZoneId) {
  const { from, box } = REFLECTION_ZONES[zone];
  const [left, top, right, bottom, height] = box;
  const bounds = new THREE.Box3().setFromPoints([
    planToWorld(left, bottom),
    planToWorld(right, top, height),
  ]);
  return {
    uBoxMin: { value: bounds.min },
    uBoxMax: { value: bounds.max },
    uProbe: { value: planToWorld(...from) },
  };
}

function addRoomLighting(
  material: THREE.MeshStandardMaterial,
  { zone, lightmapGroup, planar, isFloor = false, speckleAmount }: RoomLighting,
) {
  const slot = lightmapGroup && lightmapSlots[lightmapGroup];
  const options = {
    lightmapped: Boolean(slot),
    planar: Boolean(planar),
    isFloor,
    speckleAmount,
  };
  material.onBeforeCompile = (shader) => {
    Object.assign(
      shader.uniforms,
      zoneUniforms(zone),
      { uDay: daylightColor, uLamp: lampStrength },
      planar?.uniforms,
      slot && { tDay: slot.day, tLamp: slot.lamps },
    );
    shader.vertexShader = addToVertexShader(shader.vertexShader, options);
    shader.fragmentShader = addToFragmentShader(shader.fragmentShader, options);
  };
  material.customProgramCacheKey = () => JSON.stringify(options);
}

function applyTexture(
  material: THREE.MeshStandardMaterial,
  name: string,
  { rep, nrm }: MaterialDefinition,
) {
  const tiled = (texture: THREE.Texture) => {
    const copy = texture.clone();
    copy.repeat.setScalar(rep);
    copy.needsUpdate = true;
    return copy;
  };
  material.map = tiled(textures[name]);
  const [red, green, blue] = averageColors[name];
  material.color.r /= red;
  material.color.g /= green;
  material.color.b /= blue;
  const normalMap = textures[`${name}-normal`];
  if (!normalMap || !nrm) return;
  material.normalMap = tiled(normalMap);
  material.normalScale.setScalar(nrm);
}

function createGlowingMaterial({ color, emit }: MaterialDefinition) {
  const material = new THREE.MeshBasicMaterial({
    color: fromRgb(color),
    side: THREE.DoubleSide,
  });
  material.userData.glow = material.color.clone().multiplyScalar(emit);
  return material;
}

function letLightThrough(
  material: THREE.MeshStandardMaterial,
  name: string,
  definition: MaterialDefinition,
) {
  if (definition.kind === 'glass')
    Object.assign(material, {
      transparent: true,
      opacity: definition.op,
      depthWrite: false,
      side: THREE.DoubleSide,
    });
  if (definition.kind === 'frost') {
    material.emissive = fromRgb([170, 200, 220]);
    material.userData.skyGlow = 0.9;
  }
  if (definition.kind === 'sheer') {
    Object.assign(material, {
      transparent: true,
      opacity: 0.86,
      side: THREE.DoubleSide,
      depthWrite: true,
    });
    material.emissive = fromRgb([250, 246, 238]);
    material.userData.skyGlow = 0.42;
  }
  if (name === 'paper') {
    material.emissive = fromRgb([255, 224, 178]);
    material.side = THREE.DoubleSide;
    material.userData.isLampshade = true;
  }
}

function createSurfaceMaterial(
  name: string,
  room: string,
  group: LightmapGroup,
  definition: MaterialDefinition,
) {
  const { kind } = definition;
  const zone = zoneFor(room);
  const material = new THREE.MeshStandardMaterial({
    color: fromRgb(definition.color),
    roughness: definition.rough,
    metalness: definition.metal,
    dithering: true,
  });
  if (definition.tex) applyTexture(material, definition.tex, definition);
  letLightThrough(material, name, definition);
  if (kind === 'probe' || name.startsWith('curtain')) material.side = THREE.DoubleSide;

  const lighting: RoomLighting = {
    zone,
    lightmapGroup: KINDS_WITHOUT_LIGHTMAP.includes(kind) ? null : group,
  };
  if (kind === 'probe') lighting.speckleAmount = definition.vary || 0;
  if (name === 'tile') Object.assign(lighting, { planar: floorReflection, isFloor: true });
  if (kind === 'mirror') {
    lighting.planar = createMirrorReflection(mirrorIdFor(name, room));
    if (lighting.planar) {
      material.color.set(0xe8eceb);
      material.roughness = 0;
    }
  }
  addRoomLighting(material, lighting);
  (materialsByZone[zone] ??= []).push(material);
  return material;
}

function createMaterial(
  name: string,
  room: string,
  group: LightmapGroup,
  definition: MaterialDefinition,
): HomeMaterial {
  if (definition.kind === 'cap') return new THREE.MeshBasicMaterial({ color: WALL_TOP_COLOR });
  if (definition.kind === 'emit') return createGlowingMaterial(definition);
  return createSurfaceMaterial(name, room, group, definition);
}

export function getMaterial(
  name: string,
  room: string,
  group: LightmapGroup,
  definition: MaterialDefinition,
): HomeMaterial {
  const key = [name, room, group].join('|');
  const existing = materials.get(key);
  if (existing) return existing;
  const material = createMaterial(name, room, group, definition);
  materials.set(key, material);
  return material;
}
