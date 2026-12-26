import { isFlying } from '../navigation/flight.ts';
import { currentRoom } from '../navigation/walker.ts';
import { home } from '../scene/home.ts';
import { isOutside } from '../state.ts';
import { updateLocation } from '../ui/location.ts';
import { placeRoomDots } from '../ui/room-dots.ts';
import { renderReflections, turnReflectionsOff } from './reflections.ts';
import { camera, renderer, scene } from './stage.ts';

export function draw() {
  camera.updateMatrixWorld();
  updateLocation();
  placeRoomDots();
  turnReflectionsOff();
  if (!isOutside() && !isFlying()) renderReflections(currentRoom()?.id, home.parts);
  renderer.render(scene, camera);
}
