import { DESIGNS } from '../config/designs.ts';
import { ROOMS } from '../config/rooms.ts';
import { compassHeading } from '../navigation/angles.ts';
import { roomToName, walker } from '../navigation/walker.ts';
import { isOutside, state } from '../state.ts';
import type { RoomId } from '../types.ts';
import { byId } from './dom.ts';
import { movePositionMarker } from './mini-map.ts';

let shownText = '';

function showLocation(text: string, currentRoomId: RoomId | null) {
  if (text === shownText) return;
  shownText = text;
  byId('location').textContent = text;
  for (const { id } of ROOMS) {
    const button = byId(`room-${id}`);
    if (currentRoomId) button.setAttribute('aria-current', String(id === currentRoomId));
    else button.removeAttribute('aria-current');
  }
}

function turnCompass() {
  const heading = compassHeading(walker.yaw);
  byId('compass-degrees').textContent = `${heading}°`;
  byId('compass-cone').setAttribute('transform', `rotate(${heading})`);
}

export function updateLocation() {
  const design = DESIGNS[state.design].name;
  if (isOutside()) {
    showLocation(`Type A, ${design}`, null);
    return;
  }
  movePositionMarker(walker);
  if (state.mode === 'card') turnCompass();
  const room = roomToName();
  if (room) showLocation(`${design}, ${room.name}`, room.id);
}
