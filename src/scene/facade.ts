import * as THREE from 'three';
import { planToWorld } from '../config/plan.ts';
import { scene } from '../rendering/stage.ts';
import type { PlanPoint } from '../types.ts';

const LID_HEIGHT = 2.519;
const LID_BRIGHTNESS = 1.25;
const TRIANGLES = [0, 1, 2, 0, 2, 3];

const PANEL_CORNER_RADIUS = 13;
const PANEL_CORNER_STEPS = 6;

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

const rectangle = (left: number, top: number, right: number, bottom: number): PlanPoint[] => [
  [left, bottom],
  [right, bottom],
  [right, top],
  [left, top],
];

function roundedCorner(left: number, bottom: number): PlanPoint[] {
  const centre: PlanPoint = [left + PANEL_CORNER_RADIUS, bottom - PANEL_CORNER_RADIUS];
  const arc = Array.from({ length: PANEL_CORNER_STEPS + 1 }, (_, step): PlanPoint => {
    const angle = (Math.PI / 2) * (step / PANEL_CORNER_STEPS);
    return [
      centre[0] - PANEL_CORNER_RADIUS * Math.cos(angle),
      centre[1] + PANEL_CORNER_RADIUS * Math.sin(angle),
    ];
  });
  return [centre, ...arc];
}

const DUCT_LIDS = [rectangle(514, 1454, 896, 1499), rectangle(514, 1407, 604, 1499)];
const SOFA_WALL_PANEL_LIDS = [
  rectangle(713, 352, 720, 694),
  roundedCorner(713, 707),
  rectangle(726, 700, 929, 707),
];
const LIDS = [...DUCT_LIDS, ...SOFA_WALL_PANEL_LIDS];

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

  for (const lid of LIDS) {
    const corners = lid.map(([x, y]) => planToWorld(x, y, LID_HEIGHT).toArray());
    for (let next = 2; next < corners.length; next++)
      for (const corner of [corners[0], corners[next - 1], corners[next]])
        addVertex(corner, LID_BRIGHTNESS);
  }

  facade.geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  facade.geometry.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));
}
