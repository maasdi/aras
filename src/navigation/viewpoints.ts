import { Vector3 } from 'three';
import { CUTAWAY_HEIGHT } from '../config/dimensions.ts';
import type { Mode, OutsideMode } from '../types.ts';

export const OUTSIDE_FIELD_OF_VIEW = 42;
export const OUTSIDE_TARGETS: Record<OutsideMode, Vector3> = {
  overview: new Vector3(4.4, -0.4, -4.9),
  plan: new Vector3(4.4, 0, -5.02),
};

const HALF_VIEW = Math.tan(21 / 57.3);
const OVERVIEW_DIRECTION = new Vector3(-0.46, 0.98, 0.62).normalize();
const HOME_OUTLINE = [
  [-0.05, 0.05],
  [5.18, 0.05],
  [8.98, -2.48],
  [-0.05, -10.22],
  [8.98, -10.22],
];
const HOME_CORNERS = HOME_OUTLINE.flatMap(([x, z]) =>
  [0, CUTAWAY_HEIGHT].map((y) => new Vector3(x, y, z).sub(OUTSIDE_TARGETS.overview)),
);
const SIDE_MARGIN = 16;

function outlineOnScreen(distance: number, height: number) {
  const right = new Vector3(0, 1, 0).cross(OVERVIEW_DIRECTION).normalize();
  const up = OVERVIEW_DIRECTION.clone().cross(right);
  const points = HOME_CORNERS.map((corner) => {
    const scale = height / 2 / HALF_VIEW / (distance - corner.dot(OVERVIEW_DIRECTION));
    return [corner.dot(right) * scale, corner.dot(up) * scale];
  });
  const xs = points.map(([x]) => x);
  const ys = points.map(([, y]) => y);
  return {
    left: Math.min(...xs),
    right: Math.max(...xs),
    bottom: Math.min(...ys),
    top: Math.max(...ys),
  };
}

// Finds the closest distance that keeps the whole home clear of the header and the buttons.
export function fitOverview(width: number, height: number) {
  const headerSpace = width > height ? 14 : 76;
  const buttonSpace = height < 480 ? 104 : 116;
  let tooClose = 12;
  let farEnough = 60;
  for (let i = 0; i < 24; i++) {
    const distance = (tooClose + farEnough) / 2;
    const outline = outlineOnScreen(distance, height);
    const isTooWide = outline.right - outline.left > width - 2 * SIDE_MARGIN;
    const isTooTall = outline.top - outline.bottom > height - headerSpace - buttonSpace;
    if (isTooWide || isTooTall) tooClose = distance;
    else farEnough = distance;
  }
  const outline = outlineOnScreen(farEnough, height);
  return {
    distance: farEnough,
    shiftX: (outline.left + outline.right) / 2 / width,
    shiftY: ((buttonSpace - headerSpace) / 2 - (outline.bottom + outline.top) / 2) / height,
  };
}

function planViewpoint(width: number, height: number) {
  const usableHeight = Math.max(0.5, 1 - 190 / height);
  const toFitDepth = 10.6 / 2 / HALF_VIEW / usableHeight;
  const toFitWidth = 9.9 / 2 / HALF_VIEW / (width / height);
  return new Vector3(4.4, Math.max(toFitDepth, toFitWidth) + 1.6, -4.9);
}

export function outsideViewpoint(mode: OutsideMode, width = innerWidth, height = innerHeight) {
  if (mode === 'plan') return planViewpoint(width, height);
  return OVERVIEW_DIRECTION.clone()
    .multiplyScalar(fitOverview(width, height).distance)
    .add(OUTSIDE_TARGETS.overview);
}

export function outsideShift(mode: Mode, width = innerWidth, height = innerHeight) {
  if (mode === 'overview') {
    const { shiftX, shiftY } = fitOverview(width, height);
    return { x: shiftX, y: shiftY };
  }
  return { x: 0, y: mode === 'plan' ? 0.015 : 0 };
}
