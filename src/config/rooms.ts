import type { DesignId, Room, RoomId } from '../types.ts';
import { DESIGNS } from './designs.ts';
import { worldToPlan } from './plan.ts';

// Positions are pixels on the floor plan drawing; a third number is a height in metres.
export const ROOMS: Room[] = [
  {
    id: 'living',
    name: 'Living',
    note: 'Sofa, TV wall and balcony doors',
    stand: [470, 900],
    lookAt: [545, 330, 1.2],
    area: [290, 314, 731, 760],
    marker: [510, 600],
  },
  {
    id: 'dining',
    name: 'Dining',
    note: 'Table for six by the light wall',
    stand: [440, 1290],
    lookAt: [720, 800, 1.1],
    area: [290, 760, 845, 1165],
    marker: [630, 995],
  },
  {
    id: 'kitchen',
    name: 'Kitchen',
    note: 'Island, hob and garden window',
    stand: [400, 1140],
    lookAt: [860, 1330, 1.15],
    area: [290, 1165, 945, 1520],
    marker: [640, 1330],
  },
  {
    id: 'hall',
    name: 'Hallway',
    note: 'Leads to both bedrooms',
    stand: [770, 775],
    lookAt: [1060, 772, 1.3],
    area: [731, 691, 1068, 853],
    marker: [900, 772],
  },
  {
    id: 'bed2',
    name: 'Bedroom 2',
    note: 'Double bed and wardrobe',
    stand: [1003, 640],
    lookAt: [890, 300, 1.05],
    area: [731, 190, 1068, 691],
    marker: [900, 420],
  },
  {
    id: 'master',
    name: 'Main bedroom',
    note: 'Vanity, wardrobe and own bathroom',
    stand: [1122, 790],
    lookAt: [1275, 330, 1.0],
    area: [1068, 190, 1432, 956],
    marker: [1270, 505],
  },
  {
    id: 'bath1',
    name: 'Main bathroom',
    note: 'Walk-in shower',
    stand: [1135, 992],
    lookAt: [1310, 1160, 1.05],
    area: [1068, 956, 1432, 1190],
    marker: [1215, 1050],
  },
  {
    id: 'bath2',
    name: 'Bathroom 2',
    note: 'Wide mirror and black shower',
    stand: [892, 885],
    lookAt: [1012, 1078, 1.12],
    area: [850, 853, 1068, 1190],
    marker: [945, 1010],
  },
  {
    id: 'balcony',
    name: 'Balcony',
    note: 'Off the living room',
    stand: [335, 262],
    lookAt: [560, 215, 1.25],
    area: [290, 190, 561, 314],
    marker: [424, 262],
  },
  {
    id: 'entry',
    name: 'Entrance',
    note: 'Main door, with free wall beside it',
    stand: [545, 1165],
    lookAt: [318, 1262, 1.2],
    area: [290, 1190, 500, 1428],
    marker: [395, 1345],
  },
];

const OVERLAPPING_ROOMS_FIRST: RoomId[] = ['hall', 'entry'];
const LOOKUP_ORDER = [...OVERLAPPING_ROOMS_FIRST.map(findRoom), ...ROOMS];

export function findRoom(id: RoomId): Room {
  const room = ROOMS.find((candidate) => candidate.id === id);
  if (!room) throw new Error(`Unknown room: ${id}`);
  return room;
}

export function roomInDesign(room: Room, designId: DesignId): Room {
  return { ...room, ...DESIGNS[designId].rooms?.[room.id] };
}

export function roomNumber(room: Room): number {
  return ROOMS.findIndex(({ id }) => id === room.id) + 1;
}

export function roomAt(position: { x: number; z: number }): Room | undefined {
  const [x, y] = worldToPlan(position);
  return LOOKUP_ORDER.find(
    ({ area: [left, top, right, bottom] }) => x >= left && x <= right && y >= top && y <= bottom,
  );
}
