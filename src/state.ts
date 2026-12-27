import { DEFAULT_DESIGN } from './config/designs.ts';
import { prefersReducedMotion } from './config/quality.ts';
import { type Choices, savedChoices } from './saved-choices.ts';
import type { DesignId, Mode, OutsideMode } from './types.ts';

export interface AppState extends Omit<Choices, 'closedDoors'> {
  requestedDesign: DesignId;
  mode: Mode;
  measuring: boolean;
}

// A choice that stops the home from loading must not stop the next try as well.
const { closedDoors = [], ...choices } = window.pageRecovery.isRetry ? {} : savedChoices();
export const doorsClosedAtStart = closedDoors;

export const state: AppState = {
  design: DEFAULT_DESIGN,
  requestedDesign: choices.design ?? DEFAULT_DESIGN,
  mode: 'overview',
  hour: 19.25,
  lampsOn: true,
  furnitureIn: true,
  movieOn: true,
  fansOn: !prefersReducedMotion,
  mapShown: false,
  measuring: false,
  ...choices,
};

const isOutsideMode = (mode: Mode): mode is OutsideMode => mode === 'overview' || mode === 'plan';

export const isOutside = () => isOutsideMode(state.mode);
export const outsideMode = (): OutsideMode | null =>
  isOutsideMode(state.mode) ? state.mode : null;
