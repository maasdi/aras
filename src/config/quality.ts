export const isTouch = matchMedia('(pointer:coarse)').matches;
export const prefersReducedMotion = matchMedia('(prefers-reduced-motion:reduce)').matches;

const PHONE = {
  pixelRatio: 1.75,
  anisotropy: 4,
  textureSize: 512,
  panoramaSize: 2048,
  lightmapSize: 2048,
  lightmapMipmaps: false,
  floorReflectionScale: 0.4,
  mirrorScale: 0.6,
  reflectionSamples: 0,
  zoneReflectionSize: 128,
};

const COMPUTER = {
  pixelRatio: 2,
  anisotropy: 8,
  textureSize: 1024,
  panoramaSize: 4096,
  lightmapSize: 4096,
  lightmapMipmaps: true,
  floorReflectionScale: 0.6,
  mirrorScale: 0.85,
  reflectionSamples: 2,
  zoneReflectionSize: 256,
};

export const quality = isTouch ? PHONE : COMPUTER;
