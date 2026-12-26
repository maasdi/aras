import type { Vector3 } from 'three';
import { Euler, Quaternion } from 'three';
import type { Look } from '../types.ts';

const DEGREES_PER_RADIAN = 180 / Math.PI;

export function anglesTowards(from: Vector3, to: Vector3): Look {
  const direction = to.clone().sub(from);
  return {
    yaw: Math.atan2(-direction.x, -direction.z),
    pitch: Math.atan2(direction.y, Math.hypot(direction.x, direction.z)),
  };
}

export const shortestTurn = (angle: number) => Math.atan2(Math.sin(angle), Math.cos(angle));

export const rotationFrom = ({ yaw, pitch }: Look) =>
  new Quaternion().setFromEuler(new Euler(pitch, yaw, 0, 'YXZ'));

export const toDegrees = (radians: number) => radians * DEGREES_PER_RADIAN;

export const compassHeading = (yaw: number) => ((Math.round(toDegrees(-yaw)) % 360) + 360) % 360;
