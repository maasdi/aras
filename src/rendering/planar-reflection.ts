import * as THREE from 'three';
import { quality } from '../config/quality.ts';
import { renderer, scene } from './stage.ts';

// prettier-ignore
const CLIP_TO_TEXTURE = new THREE.Matrix4().set(
0.5, 0, 0, 0.5,
0, 0.5, 0, 0.5,
0, 0, 0.5, 0.5,
0, 0, 0, 1,
);

export class PlanarReflection {
  readonly camera = new THREE.PerspectiveCamera();
  readonly matrix = new THREE.Matrix4();
  readonly target = new THREE.WebGLRenderTarget(4, 4, {
    type: THREE.HalfFloatType,
    samples: quality.reflectionSamples,
  });
  readonly uniforms = {
    tPlanar: { value: this.target.texture },
    uPlanarM: { value: this.matrix },
    uPlanarOn: { value: 0 },
  };
  readonly point: THREE.Vector3;
  readonly normal: THREE.Vector3;
  readonly scale: number;

  constructor(point: THREE.Vector3, normal: THREE.Vector3, scale: number) {
    this.point = point;
    this.normal = normal;
    this.scale = scale;
  }

  get isActive() {
    return this.uniforms.uPlanarOn.value === 1;
  }

  setActive(active: boolean) {
    this.uniforms.uPlanarOn.value = active ? 1 : 0;
  }

  resize(width: number, height: number) {
    this.target.setSize(
      Math.max(4, Math.floor(width * this.scale)),
      Math.max(4, Math.floor(height * this.scale)),
    );
  }

  render(viewer: THREE.PerspectiveCamera) {
    const toMirror = this.point.clone().sub(viewer.position);
    const isBehindMirror = toMirror.dot(this.normal) > 0;
    if (isBehindMirror) return false;
    this.#placeCamera(viewer, toMirror);
    this.matrix
      .copy(CLIP_TO_TEXTURE)
      .multiply(this.camera.projectionMatrix)
      .multiply(this.camera.matrixWorldInverse);
    this.#clipBehindMirror();
    renderer.setRenderTarget(this.target);
    renderer.clear();
    renderer.render(scene, this.camera);
    renderer.setRenderTarget(null);
    return true;
  }

  #placeCamera(viewer: THREE.PerspectiveCamera, toMirror: THREE.Vector3) {
    const { camera, normal, point } = this;
    const ahead = new THREE.Vector3(0, 0, -1).applyQuaternion(viewer.quaternion);
    const lookingAt = ahead.add(viewer.position);
    const target = point.clone().sub(lookingAt).reflect(normal).negate().add(point);
    camera.position.copy(toMirror.reflect(normal).negate().add(point));
    camera.up.set(0, 1, 0).applyQuaternion(viewer.quaternion).reflect(normal);
    camera.lookAt(target);
    camera.near = viewer.near;
    camera.far = viewer.far;
    camera.updateMatrixWorld();
    camera.projectionMatrix.copy(viewer.projectionMatrix);
  }

  // Tilts the near plane onto the mirror so nothing behind the glass is drawn.
  #clipBehindMirror() {
    const { camera } = this;
    const plane = new THREE.Plane()
      .setFromNormalAndCoplanarPoint(this.normal, this.point)
      .applyMatrix4(camera.matrixWorldInverse);
    const clip = new THREE.Vector4(plane.normal.x, plane.normal.y, plane.normal.z, plane.constant);
    const elements = camera.projectionMatrix.elements;
    const corner = new THREE.Vector4(
      (Math.sign(clip.x) + elements[8]) / elements[0],
      (Math.sign(clip.y) + elements[9]) / elements[5],
      -1,
      (1 + elements[10]) / elements[14],
    );
    clip.multiplyScalar(2 / clip.dot(corner));
    elements[2] = clip.x;
    elements[6] = clip.y;
    elements[10] = clip.z + 1;
    elements[14] = clip.w;
  }
}
