import { Plane, Vector3 } from 'three';
import { CUTAWAY_HEIGHT } from '../config/dimensions.ts';
import { renderer } from '../rendering/stage.ts';
import { isOutside, state } from '../state.ts';
import { facade } from './facade.ts';
import { home } from './home.ts';
import { ground, sky } from './surroundings.ts';

const cutaway = new Plane(new Vector3(0, -1, 0), CUTAWAY_HEIGHT);

export function updateVisibility({ fromOutside = isOutside() } = {}) {
  const { ceilings, downlights, wallTops } = home.parts;
  sky.visible = !fromOutside;
  ground.visible = facade.visible = fromOutside;
  for (const mesh of [...ceilings, ...downlights]) mesh.visible = !fromOutside;
  for (const mesh of wallTops)
    mesh.visible = fromOutside && (state.furnitureIn || !mesh.userData.movable);
  renderer.clippingPlanes = fromOutside ? [cutaway] : [];
}

export function updateFurniture() {
  for (const mesh of home.parts.movable) mesh.visible = state.furnitureIn;
  updateVisibility();
}
