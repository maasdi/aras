import { Vector3 } from 'three';
import type { PlanPoint } from '../types.ts';

const METRES_PER_PIXEL = 8.8 / 1143;
const ORIGIN = { x: 278, y: 1525 };

export function planToWorld(planX: number, planY: number, height = 0): Vector3 {
  return new Vector3(
    (planX - ORIGIN.x) * METRES_PER_PIXEL,
    height,
    -(ORIGIN.y - planY) * METRES_PER_PIXEL,
  );
}

export function worldToPlan({ x, z }: { x: number; z: number }): PlanPoint {
  return [x / METRES_PER_PIXEL + ORIGIN.x, ORIGIN.y + z / METRES_PER_PIXEL];
}
