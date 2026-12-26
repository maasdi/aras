export interface CellMap {
  cells: Uint8Array;
  columns: number;
}

const NEIGHBOURS = [
  [1, 0],
  [-1, 0],
  [0, 1],
  [0, -1],
  [1, 1],
  [1, -1],
  [-1, 1],
  [-1, -1],
];

class PriorityQueue {
  #entries: { priority: number; value: number }[] = [];

  get isEmpty() {
    return this.#entries.length === 0;
  }

  push(priority: number, value: number) {
    const entries = this.#entries;
    let index = entries.push({ priority, value }) - 1;
    while (index > 0) {
      const parent = (index - 1) >> 1;
      if (entries[parent].priority <= entries[index].priority) break;
      this.#swap(parent, index);
      index = parent;
    }
  }

  pop() {
    const entries = this.#entries;
    const first = entries[0];
    const last = entries.pop();
    if (last && entries.length > 0) {
      entries[0] = last;
      this.#sinkFirst();
    }
    return first.value;
  }

  #sinkFirst() {
    const entries = this.#entries;
    let index = 0;
    for (;;) {
      let child = 2 * index + 1;
      if (child >= entries.length) return;
      if (child + 1 < entries.length && entries[child + 1].priority < entries[child].priority)
        child++;
      if (entries[index].priority <= entries[child].priority) return;
      this.#swap(child, index);
      index = child;
    }
  }

  #swap(a: number, b: number) {
    [this.#entries[a], this.#entries[b]] = [this.#entries[b], this.#entries[a]];
  }
}

// A* search over a grid of free cells; returns the cells from start to goal.
export function findCellPath({ cells, columns }: CellMap, start: number, goal: number): number[] {
  const goalColumn = goal % columns;
  const goalRow = Math.floor(goal / columns);
  const remaining = (cell: number) =>
    Math.hypot((cell % columns) - goalColumn, Math.floor(cell / columns) - goalRow);
  const distance = new Float64Array(cells.length).fill(Infinity);
  const previous = new Int32Array(cells.length).fill(-1);
  const queue = new PriorityQueue();
  distance[start] = 0;
  queue.push(remaining(start), start);

  while (!queue.isEmpty) {
    const cell = queue.pop();
    if (cell === goal) break;
    for (const [dx, dy] of NEIGHBOURS) {
      const next = cell + dx + dy * columns;
      if (!cells[next]) continue;
      const cutsCorner = dx && dy && (!cells[cell + dx] || !cells[cell + dy * columns]);
      if (cutsCorner) continue;
      const nextDistance = distance[cell] + Math.hypot(dx, dy);
      if (nextDistance >= distance[next]) continue;
      distance[next] = nextDistance;
      previous[next] = cell;
      queue.push(nextDistance + remaining(next), next);
    }
  }

  const path: number[] = [];
  for (let cell = goal; cell !== -1; cell = previous[cell]) path.push(cell);
  return path.reverse();
}
