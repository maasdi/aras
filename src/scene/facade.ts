import * as THREE from 'three';
import { planToWorld } from '../config/plan.ts';
import { scene } from '../rendering/stage.ts';

const LID_HEIGHT = 2.513;
const LID_BRIGHTNESS = 1.25;
const TRIANGLES = [0, 1, 2, 0, 2, 3];

type Position = [x: number, y: number, z: number];
export type FacadeWall = [
  startX: number,
  startY: number,
  endX: number,
  endY: number,
  bottom: number,
  top: number,
  normalX: number,
  normalY: number,
];

export const facade = new THREE.Mesh(
  new THREE.BufferGeometry(),
  new THREE.MeshBasicMaterial({ vertexColors: true }),
);
scene.add(facade);

function wallBrightness(normalX: number, normalY: number) {
  if (normalX < 0) return 0.78;
  if (normalX > 0) return 0.6;
  return normalY < 0 ? 1 : 0.7;
}

function wallCorners([startX, startY, endX, endY, bottom, top, normalX, normalY]: FacadeWall) {
  const corners: Position[] = [
    [startX, bottom, -startY],
    [endX, bottom, -endY],
    [endX, top, -endY],
    [startX, top, -startY],
  ];
  const facesInward = (endY - startY) * normalX - (endX - startX) * normalY < 0;
  return facesInward ? [corners[1], corners[0], corners[3], corners[2]] : corners;
}

export function buildFacade(walls: FacadeWall[]) {
  const positions: number[] = [];
  const colors: number[] = [];
  const addVertex = (position: Position, brightness: number) => {
    positions.push(...position);
    colors.push(brightness, brightness, brightness);
  };

  for (const wall of walls) {
    const brightness = wallBrightness(wall[6], wall[7]);
    const corners = wallCorners(wall);
    for (const index of TRIANGLES)
      addVertex(corners[index], brightness * (0.55 + (0.45 * corners[index][1]) / 3));
  }

  const addLid = (from: THREE.Vector3, to: THREE.Vector3) => {
    const corners: Position[] = [
      [from.x, LID_HEIGHT, from.z],
      [to.x, LID_HEIGHT, from.z],
      [to.x, LID_HEIGHT, to.z],
      [from.x, LID_HEIGHT, to.z],
    ];
    for (const index of TRIANGLES) addVertex(corners[index], LID_BRIGHTNESS);
  };
  const ductCorner = planToWorld(514, 1499);
  addLid(ductCorner, planToWorld(896, 1454));
  addLid(ductCorner, planToWorld(604, 1407));

  facade.geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  facade.geometry.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));
}
