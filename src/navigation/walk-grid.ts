import { Vector3 } from 'three';
import { BODY_RADIUS, EYE_HEIGHT } from '../config/dimensions.ts';
import { type CellMap, findCellPath } from './path-finder.ts';

export type Obstacle = readonly [number, number, number, number, ...unknown[]];

const CELL_SIZE = 0.05;
const COLUMNS = Math.ceil(9.2 / CELL_SIZE);
const ROWS = Math.ceil(10.4 / CELL_SIZE);
const HOME_BOUNDS = { minX: 0.2, maxX: 8.75, minY: 0.2, maxY: 10.05 };
const KITCHEN_YARD = { maxX: 1.8, minY: 0.9 };

function isInsideHome(x: number, y: number) {
  const { minX, maxX, minY, maxY } = HOME_BOUNDS;
  const nearEdge = x > KITCHEN_YARD.maxX ? minY : KITCHEN_YARD.minY;
  return x > minX && x < maxX && y > nearEdge && y < maxY;
}

function touches([minX, minY, maxX, maxY]: Obstacle, x: number, y: number) {
  const dx = Math.max(minX - x, 0, x - maxX);
  const dy = Math.max(minY - y, 0, y - maxY);
  return dx * dx + dy * dy < BODY_RADIUS * BODY_RADIUS;
}

export class WalkGrid implements CellMap {
  readonly columns = COLUMNS;
  cells: Uint8Array;

  constructor(obstacles: Obstacle[], start: Vector3) {
    this.cells = this.#findFreeCells(obstacles);
    this.cells = this.#keepReachable(this.#nearestCell(start));
  }

  isFree(x: number, z: number) {
    const column = Math.floor(x / CELL_SIZE);
    const row = Math.floor(-z / CELL_SIZE);
    if (column < 0 || row < 0 || column >= COLUMNS || row >= ROWS) return false;
    return this.cells[row * COLUMNS + column] === 1;
  }

  nearestStandingPoint(position: Vector3) {
    return this.#centreOf(this.#nearestCell(position));
  }

  findPath(from: Vector3, to: Vector3) {
    const cells = findCellPath(this, this.#nearestCell(from), this.#nearestCell(to));
    return this.#straighten(cells.map((cell) => this.#centreOf(cell))).slice(1);
  }

  #findFreeCells(obstacles: Obstacle[]) {
    const cells = new Uint8Array(COLUMNS * ROWS);
    for (let row = 0; row < ROWS; row++)
      for (let column = 0; column < COLUMNS; column++) {
        const x = (column + 0.5) * CELL_SIZE;
        const y = (row + 0.5) * CELL_SIZE;
        const isFree = isInsideHome(x, y) && !obstacles.some((obstacle) => touches(obstacle, x, y));
        cells[row * COLUMNS + column] = isFree ? 1 : 0;
      }
    return cells;
  }

  #keepReachable(start: number) {
    const reachable = new Uint8Array(this.cells.length);
    const pending = [start];
    reachable[start] = 1;
    for (let cell = pending.pop(); cell !== undefined; cell = pending.pop()) {
      for (const step of [1, -1, COLUMNS, -COLUMNS]) {
        const next = cell + step;
        if (!this.cells[next] || reachable[next]) continue;
        reachable[next] = 1;
        pending.push(next);
      }
    }
    return reachable;
  }

  #nearestCell({ x, z }: Vector3) {
    const column = Math.floor(x / CELL_SIZE);
    const row = Math.floor(-z / CELL_SIZE);
    let nearest = -1;
    let shortest = Infinity;
    this.cells.forEach((isFree, cell) => {
      if (!isFree) return;
      const distance = ((cell % COLUMNS) - column) ** 2 + (Math.floor(cell / COLUMNS) - row) ** 2;
      if (distance >= shortest) return;
      shortest = distance;
      nearest = cell;
    });
    return nearest;
  }

  #centreOf(cell: number) {
    return new Vector3(
      ((cell % COLUMNS) + 0.5) * CELL_SIZE,
      EYE_HEIGHT,
      -(Math.floor(cell / COLUMNS) + 0.5) * CELL_SIZE,
    );
  }

  #isClearBetween(from: Vector3, to: Vector3) {
    const steps = Math.ceil(from.distanceTo(to) / (CELL_SIZE * 0.5));
    for (let step = 0; step <= steps; step++) {
      const amount = step / steps;
      if (!this.isFree(from.x + (to.x - from.x) * amount, from.z + (to.z - from.z) * amount))
        return false;
    }
    return true;
  }

  #straighten(points: Vector3[]) {
    const corners = [points[0]];
    let index = 0;
    while (index < points.length - 1) {
      let furthest = points.length - 1;
      while (furthest > index + 1 && !this.#isClearBetween(points[index], points[furthest]))
        furthest--;
      corners.push(points[furthest]);
      index = furthest;
    }
    return corners;
  }
}
