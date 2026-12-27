import { DESIGN_IDS } from './config/designs.ts';
import type { DesignId, DoorId } from './types.ts';

export interface Choices {
  design: DesignId;
  hour: number;
  lampsOn: boolean;
  furnitureIn: boolean;
  movieOn: boolean;
  fansOn: boolean;
  mapShown: boolean;
  closedDoors: DoorId[];
}

const STORAGE_KEY = 'aras-choices';
const EARLIEST_HOUR = 8;
const LATEST_HOUR = 22;

const isBoolean = (value: unknown) => typeof value === 'boolean';

const IS_VALID: Record<keyof Choices, (value: unknown) => boolean> = {
  design: (value) => DESIGN_IDS.some((id) => id === value),
  hour: (value) => typeof value === 'number' && value >= EARLIEST_HOUR && value <= LATEST_HOUR,
  lampsOn: isBoolean,
  furnitureIn: isBoolean,
  movieOn: isBoolean,
  fansOn: isBoolean,
  mapShown: isBoolean,
  closedDoors: (value) => Array.isArray(value) && value.every((id) => typeof id === 'string'),
};

export function readChoices(text: string | null): Partial<Choices> {
  try {
    const saved: unknown = JSON.parse(text ?? '{}');
    const isKnown = ([name, value]: [string, unknown]) =>
      Object.hasOwn(IS_VALID, name) && IS_VALID[name as keyof Choices](value);
    return Object.fromEntries(Object.entries(saved ?? {}).filter(isKnown));
  } catch {
    return {};
  }
}

export function savedChoices(): Partial<Choices> {
  try {
    return readChoices(localStorage.getItem(STORAGE_KEY));
  } catch {
    return {};
  }
}

/** Keeps only what the visitor changed, so everything else follows the newest defaults. */
export function rememberChoice(choice: Partial<Choices>) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify({ ...savedChoices(), ...choice }));
  } catch {
    // Private browsing can refuse to save; the page works the same without it.
  }
}
