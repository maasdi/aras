import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { camera, canvas } from '../rendering/stage.ts';
import type { OutsideMode } from '../types.ts';
import { OUTSIDE_TARGETS, outsideViewpoint } from './viewpoints.ts';

export const orbit = new OrbitControls(camera, canvas);
Object.assign(orbit, {
  enableDamping: true,
  minDistance: 4,
  maxDistance: 60,
  maxPolarAngle: 1.3,
  zoomSpeed: 0.8,
});

export function startOrbiting(mode: OutsideMode) {
  orbit.target.copy(OUTSIDE_TARGETS[mode]);
  orbit.enabled = true;
  orbit.update();
}

export function resetOutsideCamera(mode: OutsideMode) {
  camera.position.copy(outsideViewpoint(mode));
  orbit.target.copy(OUTSIDE_TARGETS[mode]);
  orbit.update();
}
