import * as THREE from 'three';
import { quality } from '../config/quality.ts';
import { reachedGraphicsCard } from '../rendering/graphics-check.ts';
import { renderer } from '../rendering/stage.ts';
import { download } from './downloads.ts';

type Picture = ImageBitmap | HTMLCanvasElement;
type Decoder = (blob: Blob, maxSize: number) => Promise<Picture>;

interface TextureOptions {
  srgb?: boolean;
  repeat?: boolean;
  maxSize?: number;
  counted?: boolean;
  mipmaps?: boolean;
}

const RAW_PIXELS: ImageBitmapOptions = { colorSpaceConversion: 'none', premultiplyAlpha: 'none' };
let graphicsCardIsWeak = false;

export const isGraphicsCardWeak = () => graphicsCardIsWeak;

async function decodeAsBitmap(blob: Blob, maxSize: number) {
  const bitmap = await createImageBitmap(blob, RAW_PIXELS);
  if (bitmap.width <= maxSize) return bitmap;
  const smaller = await createImageBitmap(bitmap, {
    ...RAW_PIXELS,
    resizeWidth: maxSize,
    resizeHeight: Math.round((bitmap.height * maxSize) / bitmap.width),
    resizeQuality: 'high',
  });
  bitmap.close();
  return smaller;
}

async function decodeAsCanvas(blob: Blob, maxSize: number) {
  const picture = new Image();
  const url = URL.createObjectURL(blob);
  picture.src = url;
  await picture.decode();
  const scale = Math.min(1, maxSize / picture.naturalWidth);
  const canvas = document.createElement('canvas');
  canvas.width = Math.round(picture.naturalWidth * scale);
  canvas.height = Math.round(picture.naturalHeight * scale);
  canvas.getContext('2d')?.drawImage(picture, 0, 0, canvas.width, canvas.height);
  URL.revokeObjectURL(url);
  return canvas;
}

function createTexture(
  source: Picture,
  { srgb, repeat, mipmaps }: { srgb: boolean; repeat: boolean; mipmaps: boolean },
) {
  const texture = new THREE.Texture(source);
  texture.flipY = false;
  texture.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
  if (repeat) texture.wrapS = texture.wrapT = THREE.RepeatWrapping;
  if (!mipmaps) {
    texture.generateMipmaps = false;
    texture.minFilter = THREE.LinearFilter;
  }
  texture.anisotropy = quality.anisotropy;
  texture.needsUpdate = true;
  return texture;
}

// Some phones silently drop large textures, so each one is checked and retried smaller.
export async function loadTexture(
  path: string,
  {
    srgb = true,
    repeat = false,
    maxSize = 4096,
    counted = true,
    mipmaps = true,
  }: TextureOptions = {},
): Promise<THREE.Texture> {
  const blob = await download(path, { counted });
  const needsCheck = !repeat;
  const attempts: [Decoder, number][] = [
    [decodeAsBitmap, maxSize],
    [decodeAsBitmap, 1280],
    [decodeAsCanvas, 1280],
    [decodeAsCanvas, 1024],
    [decodeAsCanvas, 512],
  ];
  for (const [index, [decode, size]] of attempts.entries()) {
    const isLast = index === attempts.length - 1;
    if (graphicsCardIsWeak && index === 0 && needsCheck) continue;
    let source: Picture;
    try {
      source = await decode(blob, size);
    } catch (error) {
      if (isLast) throw error;
      continue;
    }
    const texture = createTexture(source, { srgb, repeat, mipmaps });
    if (!needsCheck) return texture;
    renderer.initTexture(texture);
    const arrived = reachedGraphicsCard(texture);
    if (source instanceof ImageBitmap) source.close();
    if (arrived || isLast) return texture;
    graphicsCardIsWeak = true;
    texture.dispose();
  }
  throw new Error(`${path} could not be shown`);
}
