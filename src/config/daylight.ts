import type { Rgb } from '../types.ts';

export interface Daylight {
  hour: number;
  daylight: Rgb;
  evening: number;
  sky: number;
  lamps: number;
  ground: Rgb;
  wallTops: number;
  exposure: number;
}

const KEYFRAMES: Daylight[] = [
  {
    hour: 8,
    daylight: [0.92, 0.9, 0.9],
    evening: 0,
    sky: 1.1,
    lamps: 0.7,
    ground: [0.4, 0.36, 0.31],
    wallTops: 1,
    exposure: 1,
  },
  {
    hour: 12,
    daylight: [1, 0.98, 0.95],
    evening: 0,
    sky: 1.25,
    lamps: 0.6,
    ground: [0.46, 0.41, 0.35],
    wallTops: 1.1,
    exposure: 1,
  },
  {
    hour: 17,
    daylight: [0.95, 0.86, 0.74],
    evening: 0,
    sky: 1.1,
    lamps: 0.8,
    ground: [0.38, 0.3, 0.23],
    wallTops: 0.95,
    exposure: 1,
  },
  {
    hour: 18.4,
    daylight: [0.44, 0.3, 0.25],
    evening: 0.75,
    sky: 0.95,
    lamps: 1,
    ground: [0.1, 0.07, 0.075],
    wallTops: 0.45,
    exposure: 1.05,
  },
  {
    hour: 19.25,
    daylight: [0.15, 0.115, 0.12],
    evening: 1,
    sky: 0.9,
    lamps: 1.1,
    ground: [0.022, 0.021, 0.036],
    wallTops: 0.26,
    exposure: 1.12,
  },
  {
    hour: 20.4,
    daylight: [0.022, 0.025, 0.05],
    evening: 1,
    sky: 0.1,
    lamps: 1.1,
    ground: [0.008, 0.01, 0.02],
    wallTops: 0.16,
    exposure: 1.12,
  },
  {
    hour: 22,
    daylight: [0.014, 0.018, 0.04],
    evening: 1,
    sky: 0.05,
    lamps: 1.1,
    ground: [0.006, 0.007, 0.015],
    wallTops: 0.13,
    exposure: 1.12,
  },
];

const mix = (from: number, to: number, amount: number) => from + (to - from) * amount;

const mixColor = (from: Rgb, to: Rgb, amount: number): Rgb => [
  mix(from[0], to[0], amount),
  mix(from[1], to[1], amount),
  mix(from[2], to[2], amount),
];

export function daylightAt(hour: number): Daylight {
  let index = 0;
  while (index < KEYFRAMES.length - 2 && KEYFRAMES[index + 1].hour < hour) index++;
  const before = KEYFRAMES[index];
  const after = KEYFRAMES[index + 1];
  const amount = Math.max(0, Math.min(1, (hour - before.hour) / (after.hour - before.hour)));
  return {
    hour,
    daylight: mixColor(before.daylight, after.daylight, amount),
    evening: mix(before.evening, after.evening, amount),
    sky: mix(before.sky, after.sky, amount),
    lamps: mix(before.lamps, after.lamps, amount),
    ground: mixColor(before.ground, after.ground, amount),
    wallTops: mix(before.wallTops, after.wallTops, amount),
    exposure: mix(before.exposure, after.exposure, amount),
  };
}
