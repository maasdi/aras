import { planToWorld } from '../config/plan.ts';
import { ROOMS, roomInDesign, roomNumber } from '../config/rooms.ts';
import { camera } from '../rendering/stage.ts';
import { state } from '../state.ts';
import type { Room, RoomId } from '../types.ts';
import { byId } from './dom.ts';

const MARKER_HEIGHT = 0.9;
const PREVIEW_SPACE = 260;

const paddedNumber = (room: Room) => String(roomNumber(room)).padStart(2, '0');

const dotMarkup = (room: Room) => `
  <button id="dot-${room.id}" aria-label="${room.name}">
    <i>${paddedNumber(room)}</i>
    <figure><img alt="" data-thumbnail="${room.id}"><figcaption>${room.name}</figcaption></figure>
  </button>`;

const listMarkup = (room: Room) =>
  `<button id="room-${room.id}"><span>${paddedNumber(room)}</span>${room.name}</button>`;

export function setUpRoomButtons({
  onListRoom,
  onDot,
}: {
  onListRoom: (id: RoomId) => void;
  onDot: (id: RoomId) => void;
}) {
  byId('room-list').innerHTML = ROOMS.map(listMarkup).join('');
  byId('room-dots').innerHTML = ROOMS.map(dotMarkup).join('');
  for (const { id } of ROOMS) {
    byId(`room-${id}`).onclick = () => onListRoom(id);
    byId(`dot-${id}`).onclick = () => onDot(id);
  }
}

export function placeRoomDots() {
  if (state.mode !== 'plan') return;
  for (const room of ROOMS) {
    const { id, marker } = roomInDesign(room, state.design);
    const spot = planToWorld(...marker, MARKER_HEIGHT).project(camera);
    const x = ((spot.x + 1) / 2) * innerWidth;
    const y = ((1 - spot.y) / 2) * innerHeight;
    const dot = byId(`dot-${id}`);
    dot.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`;
    dot.classList.toggle('low', y < PREVIEW_SPACE);
  }
}
