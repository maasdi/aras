import type { PlanPointWithHeight } from '../types.ts';

export type ZoneId = 'main' | 'hall' | 'bed2' | 'master' | 'bath1' | 'bath2';

interface ReflectionZone {
  from: PlanPointWithHeight;
  box: [left: number, top: number, right: number, bottom: number, height: number];
}

// Each zone reflects its own surroundings: `from` is the capture point, `box` is left, top, right, bottom, height.
export const REFLECTION_ZONES: Record<ZoneId, ReflectionZone> = {
  main: { from: [600, 800, 1.35], box: [301, 323, 839, 1408, 2.85] },
  hall: { from: [930, 772, 1.3], box: [743, 701, 1057, 843, 2.5] },
  bed2: { from: [1015, 520, 1.4], box: [743, 220, 1057, 681, 2.85] },
  master: { from: [1130, 700, 1.4], box: [1080, 220, 1421, 947, 2.85] },
  bath1: { from: [1200, 1040, 1.4], box: [1080, 966, 1421, 1181, 2.5] },
  bath2: { from: [940, 1000, 1.4], box: [862, 863, 1057, 1181, 2.5] },
};

export const ZONE_IDS = Object.keys(REFLECTION_ZONES) as ZoneId[];

const isZone = (room: string): room is ZoneId => room in REFLECTION_ZONES;

export const zoneFor = (room: string): ZoneId => (isZone(room) ? room : 'main');
