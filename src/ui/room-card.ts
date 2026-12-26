import { ROOMS, findRoom, roomInDesign, roomNumber } from '../config/rooms.ts';
import { draw } from '../rendering/draw.ts';
import { canvas } from '../rendering/stage.ts';
import { state } from '../state.ts';
import type { RoomId } from '../types.ts';
import { byId } from './dom.ts';

const MAX_BACKDROP_WIDTH = 900;

export function describeCard(roomId: RoomId) {
  const room = roomInDesign(findRoom(roomId), state.requestedDesign);
  byId('card-name').textContent = room.name;
  byId('card-note').textContent = room.note;
  byId('card-number').textContent = `Room ${roomNumber(room)} of ${ROOMS.length}`;
}

export function copyViewToBackdrop() {
  draw();
  const backdrop = byId<HTMLCanvasElement>('card-backdrop');
  backdrop.width = Math.min(MAX_BACKDROP_WIDTH, canvas.width);
  backdrop.height = Math.round((backdrop.width * canvas.height) / canvas.width);
  backdrop.getContext('2d')?.drawImage(canvas, 0, 0, backdrop.width, backdrop.height);
}

export function fadeViewIn() {
  requestAnimationFrame(() =>
    requestAnimationFrame(() => {
      canvas.style.opacity = '';
    }),
  );
}
