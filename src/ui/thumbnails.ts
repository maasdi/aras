import { ROOMS } from '../config/rooms.ts';
import { aimCamera, placeInRoom, walker } from '../navigation/walker.ts';
import { draw } from '../rendering/draw.ts';
import { camera, canvas } from '../rendering/stage.ts';
import { updateSize, withTemporarySize } from '../rendering/viewport.ts';
import { updateVisibility } from '../scene/visibility.ts';
import { state } from '../state.ts';
import type { RoomId } from '../types.ts';

const THUMBNAIL_SIZE = { width: 304, height: 200 };
const JPEG_QUALITY = 0.84;

function photographRoom(id: RoomId) {
  placeInRoom(id);
  aimCamera(camera);
  draw();
  const url = canvas.toDataURL('image/jpeg', JPEG_QUALITY);
  for (const picture of document.querySelectorAll<HTMLImageElement>(`[data-thumbnail="${id}"]`))
    picture.src = url;
}

export function takeThumbnails() {
  const { mode } = state;
  const { yaw, pitch } = walker;
  const position = walker.position.clone();
  const cameraPosition = camera.position.clone();
  const cameraRotation = camera.quaternion.clone();

  state.mode = 'walk';
  updateVisibility();
  withTemporarySize(THUMBNAIL_SIZE, () => ROOMS.forEach(({ id }) => photographRoom(id)));

  walker.position.copy(position);
  Object.assign(walker, { yaw, pitch, visited: null });
  camera.position.copy(cameraPosition);
  camera.quaternion.copy(cameraRotation);
  state.mode = mode;
  updateVisibility();
  updateSize();
}
