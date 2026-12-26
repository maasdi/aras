import { Color, MeshStandardMaterial } from 'three';
import { type Daylight, daylightAt } from '../config/daylight.ts';
import { daylightColor, lampStrength } from '../rendering/lightmaps.ts';
import { type HomeMaterial, WALL_TOP_COLOR } from '../rendering/materials.ts';
import { renderer } from '../rendering/stage.ts';
import { state } from '../state.ts';
import { facade } from './facade.ts';
import { home } from './home.ts';
import { setMovieBrightness } from './movie.ts';
import { ground, sky } from './surroundings.ts';

const FACADE_COLOR = '#c9b39a';
const SUNSET_TINT = new Color('#ff9a80');
const LAMP_OFF_GLOW = 0.04;

function lightGlowingMaterial(material: HomeMaterial, light: Daylight, lampsOn: boolean) {
  const { isLampshade, glow, skyGlow } = material.userData;
  if (glow) material.color.copy(glow).multiplyScalar(lampsOn ? 1 : LAMP_OFF_GLOW);
  if (!(material instanceof MeshStandardMaterial)) return;
  if (isLampshade) material.emissiveIntensity = lampsOn ? 0.1 + 0.22 * light.evening : 0;
  if (skyGlow) {
    const skyBrightness = Math.min(1, light.sky * (1 - light.evening * 0.45));
    material.userData.skyColor ??= material.emissive.clone();
    material.emissiveIntensity = skyGlow * skyBrightness;
    material.emissive.copy(material.userData.skyColor).lerp(SUNSET_TINT, light.evening * 0.55);
  }
}

export function applyLight() {
  const light = daylightAt(state.hour);
  const { lampsOn } = state;
  const lampLight = lampsOn ? 1 : 0;

  daylightColor.value.setRGB(...light.daylight);
  lampStrength.value = light.lamps * lampLight;
  for (const { material } of home.parts.all) lightGlowingMaterial(material, light, lampsOn);

  const wallTopLight = light.wallTops * (lampsOn || light.evening < 0.5 ? 1 : 0.6);
  for (const { material } of home.parts.wallTops)
    material.color.set(WALL_TOP_COLOR).multiplyScalar(wallTopLight);
  facade.material.color.set(FACADE_COLOR).multiplyScalar(light.wallTops * 0.72);
  setMovieBrightness(light.evening);

  sky.material.uniforms.evening.value = light.evening;
  sky.material.uniforms.brightness.value = light.sky;
  ground.material.uniforms.base.value.setRGB(...light.ground);
  ground.material.uniforms.warmth.value = lampLight * (0.25 + light.evening * 0.75);
  renderer.toneMappingExposure = light.exposure * (lampsOn ? 1 : 1 + light.evening * 0.9);
}
