import * as THREE from 'three';
import { planToWorld } from '../config/plan.ts';
import { quality } from '../config/quality.ts';
import { REFLECTION_ZONES, ZONE_IDS, type ZoneId } from '../config/reflection-zones.ts';
import { updateVisibility } from '../scene/visibility.ts';
import { materialsInZone } from './materials.ts';
import { turnReflectionsOff } from './reflections.ts';
import { renderer, scene } from './stage.ts';

const blurrer = new THREE.PMREMGenerator(renderer);
const cubeTarget = new THREE.WebGLCubeRenderTarget(quality.zoneReflectionSize, {
  type: THREE.HalfFloatType,
  generateMipmaps: false,
});
const cubeCamera = new THREE.CubeCamera(0.05, 600, cubeTarget);
const captures: Partial<Record<ZoneId, THREE.WebGLRenderTarget>> = {};

function captureZone(zone: ZoneId) {
  cubeCamera.position.copy(planToWorld(...REFLECTION_ZONES[zone].from));
  cubeCamera.updateMatrixWorld();
  cubeCamera.update(renderer, scene);
  const previous = captures[zone];
  const capture = blurrer.fromCubemap(cubeTarget.texture);
  captures[zone] = capture;
  for (const material of materialsInZone(zone)) {
    if (!material.envMap) material.needsUpdate = true;
    material.envMap = capture.texture;
  }
  previous?.dispose();
}

export function captureZoneReflections(passes = 1) {
  updateVisibility({ fromOutside: false });
  turnReflectionsOff();
  const toneMapping = renderer.toneMapping;
  renderer.toneMapping = THREE.NoToneMapping;
  for (let pass = 0; pass < passes; pass++) ZONE_IDS.forEach(captureZone);
  renderer.toneMapping = toneMapping;
  updateVisibility();
}
