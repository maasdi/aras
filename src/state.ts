import { DEFAULT_DESIGN } from './config/designs.ts';
import { prefersReducedMotion } from './config/quality.ts';
import type { DesignId, Mode, OutsideMode } from './types.ts';

export interface AppState {
  design: DesignId;
  requestedDesign: DesignId;
  mode: Mode;
  hour: number;
  lampsOn: boolean;
  furnitureIn: boolean;
  movieOn: boolean;
  fansOn: boolean;
  measuring: boolean;
}

export const state: AppState = {
  design: DEFAULT_DESIGN,
  requestedDesign: DEFAULT_DESIGN,
  mode: 'overview',
  hour: 19.25,
  lampsOn: true,
  furnitureIn: true,
  movieOn: true,
  fansOn: !prefersReducedMotion,
  measuring: false,
};

const isOutsideMode = (mode: Mode): mode is OutsideMode => mode === 'overview' || mode === 'plan';

export const isOutside = () => isOutsideMode(state.mode);
export const outsideMode = (): OutsideMode | null =>
  isOutsideMode(state.mode) ? state.mode : null;
