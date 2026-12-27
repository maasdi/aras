import type { Vector3 } from 'three';
import { planToWorld } from '../config/plan.ts';
import { ROOMS } from '../config/rooms.ts';
import { toDegrees } from '../navigation/angles.ts';
import { rememberChoice } from '../saved-choices.ts';
import { home } from '../scene/home.ts';
import { state } from '../state.ts';
import type { Collider, Room, RoomId } from '../types.ts';
import { byId } from './dom.ts';

const MAP_HEIGHT = 10.3;

function roomShape({ id, area: [left, top, right, bottom] }: Room) {
  const from = planToWorld(left, top);
  const to = planToWorld(right, bottom);
  return `<rect data-room="${id}" x="${from.x}" y="${MAP_HEIGHT + from.z}" width="${to.x - from.x}" height="${to.z - from.z}" fill="#5a4638"/>`;
}

function wallShape([minX, minY, maxX, maxY]: Collider) {
  return `<rect x="${minX}" y="${MAP_HEIGHT - maxY}" width="${maxX - minX}" height="${maxY - minY}" fill="#f3e9dc"/>`;
}

const POSITION_MARKER = `
  <g id="map-position">
    <path d="M0 0L-.55 -1.1L.55 -1.1Z" fill="#f3e9dc" opacity=".55"/>
    <circle r=".26" fill="#eab679" stroke="#241a16" stroke-width=".08"/>
  </g>`;

export function drawMiniMap({ onRoom }: { onRoom: (id: RoomId) => void }) {
  const walls = home.colliders.filter(([, , , , group]) => group === 'wall');
  byId('mini-map').innerHTML = `
    <svg viewBox="-.1 -.1 9.2 10.5" role="img" aria-label="Floor plan with your position">
      ${ROOMS.map(roomShape).join('')}${walls.map(wallShape).join('')}${POSITION_MARKER}
    </svg>`;
  for (const shape of byId('mini-map').querySelectorAll<SVGElement>('[data-room]'))
    shape.onclick = () => onRoom(shape.dataset.room as RoomId);
}

export function movePositionMarker({ position, yaw }: { position: Vector3; yaw: number }) {
  const x = position.x.toFixed(3);
  const y = (MAP_HEIGHT + position.z).toFixed(3);
  const degrees = toDegrees(-yaw).toFixed(1);
  byId('map-position').setAttribute('transform', `translate(${x} ${y}) rotate(${degrees})`);
}

export function showMiniMap() {
  byId('mini-map').hidden = !state.mapShown;
  byId('map-switch').setAttribute('aria-pressed', String(state.mapShown));
}

export function toggleMiniMap() {
  state.mapShown = !state.mapShown;
  rememberChoice({ mapShown: state.mapShown });
  showMiniMap();
}
