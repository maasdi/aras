import * as THREE from 'three';
import checkFragmentShader from './shaders/graphics-check.frag.glsl?raw';
import { renderer } from './stage.ts';

const target = new THREE.WebGLRenderTarget(1, 1);
const checkScene = new THREE.Scene();
const checkCamera = new THREE.Camera();
const screen = new THREE.Mesh(
  new THREE.PlaneGeometry(2, 2),
  new THREE.ShaderMaterial({
    uniforms: { picture: { value: null } },
    depthTest: false,
    vertexShader: 'void main(){gl_Position=vec4(position.xy,0.,1.);}',
    fragmentShader: checkFragmentShader,
  }),
);
screen.frustumCulled = false;
checkScene.add(screen);

export function reachedGraphicsCard(texture: THREE.Texture) {
  const pixel = new Uint8Array(4);
  screen.material.uniforms.picture.value = texture;
  renderer.setRenderTarget(target);
  renderer.render(checkScene, checkCamera);
  renderer.readRenderTargetPixels(target, 0, 0, 1, 1, pixel);
  renderer.setRenderTarget(null);
  const pixelWasRead = pixel[3] === 255;
  return !pixelWasRead || pixel[0] > 2;
}
