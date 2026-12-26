import { Color, type Texture } from 'three';
import type { LightmapPair, MeshGroup } from '../types.ts';

export const daylightColor = { value: new Color(1, 1, 1) };
export const lampStrength = { value: 1 };

export type LightmapGroup = MeshGroup | 'bathroom';

interface LightmapSlot {
  day: { value: Texture | null };
  lamps: { value: Texture | null };
}

const emptySlot = (): LightmapSlot => ({ day: { value: null }, lamps: { value: null } });

// Meshes read the lightmap of their group; swapping the value here relights all of them at once.
export const lightmapSlots: Record<LightmapGroup, LightmapSlot> = {
  fixed: emptySlot(),
  loose: emptySlot(),
  bathroom: emptySlot(),
};

export function useLightmaps(group: LightmapGroup, { day, lamps }: LightmapPair) {
  lightmapSlots[group].day.value = day;
  lightmapSlots[group].lamps.value = lamps;
}
