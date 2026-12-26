import * as THREE from 'three';
import { byId } from '../ui/dom.ts';

export const canvas = byId<HTMLCanvasElement>('view');

function createRenderer() {
  try {
    return new THREE.WebGLRenderer({
      canvas,
      antialias: true,
      powerPreference: 'high-performance',
    });
  } catch {
    return new THREE.WebGLRenderer({ canvas });
  }
}

export const renderer = createRenderer();
renderer.toneMapping = THREE.CustomToneMapping;
renderer.localClippingEnabled = false;
canvas.addEventListener('webglcontextrestored', () => location.reload());

export const scene = new THREE.Scene();
export const camera = new THREE.PerspectiveCamera(62, 1, 0.04, 600);
