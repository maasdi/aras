import type { Design, DesignId } from '../types.ts';

export const DEFAULT_DESIGN: DesignId = 'show-unit';

export const DESIGNS: Record<DesignId, Design> = {
  'show-unit': {
    name: 'Show Unit',
    folder: 'designs/show-unit',
  },
  'walnut-cafe': {
    name: 'Walnut Café',
    folder: 'designs/walnut-cafe',
    movie: 'designs/walnut-cafe/movie.webp',
    rooms: {
      living: {
        note: 'Olive corner sofa and movie wall',
        stand: [654, 856],
        lookAt: [352, 575, 1.25],
      },
      dining: { note: 'Dark round table and plant shelves', marker: [545, 905] },
      kitchen: { note: 'Marble bar with two stools' },
      entry: { note: 'Shoe cabinet and big mirror' },
      master: { note: 'Make-up table and tall leaning mirror' },
      bed2: { note: 'Single bed and work desk', lookAt: [835, 370, 0.95] },
    },
  },
};

export const DESIGN_IDS = Object.keys(DESIGNS) as DesignId[];
