import * as THREE from 'three';
import { scene } from '../rendering/stage.ts';
import groundFragmentShader from './shaders/ground.frag.glsl?raw';
import groundVertexShader from './shaders/ground.vert.glsl?raw';
import skyFragmentShader from './shaders/sky.frag.glsl?raw';
import skyVertexShader from './shaders/sky.vert.glsl?raw';

export const sky = new THREE.Mesh(
  new THREE.SphereGeometry(300, 48, 32),
  new THREE.ShaderMaterial({
    side: THREE.BackSide,
    depthWrite: false,
    uniforms: {
      dayView: { value: null as THREE.Texture | null },
      eveningView: { value: null as THREE.Texture | null },
      evening: { value: 1 },
      brightness: { value: 1 },
    },
    vertexShader: skyVertexShader,
    fragmentShader: skyFragmentShader,
  }),
);
sky.renderOrder = -5;
sky.position.y = 1.5;

export const ground = new THREE.Mesh(
  new THREE.PlaneGeometry(90, 90),
  new THREE.ShaderMaterial({
    uniforms: { base: { value: new THREE.Color() }, warmth: { value: 1 } },
    vertexShader: groundVertexShader,
    fragmentShader: groundFragmentShader,
  }),
);
ground.rotation.x = -Math.PI / 2;
ground.position.y = -0.06;

scene.add(sky, ground);

export function setOutsideViews({ day, evening }: { day: THREE.Texture; evening: THREE.Texture }) {
  sky.material.uniforms.dayView.value = day;
  sky.material.uniforms.eveningView.value = evening;
}
