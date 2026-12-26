import * as THREE from 'three';
import { wake } from '../rendering/frame-loop.ts';
import { scene } from '../rendering/stage.ts';
import { isOutside, state } from '../state.ts';
import { byId } from './dom.ts';
import { formatDistance } from './format.ts';
import { hideNotice, showNotice } from './notice.ts';
import { closePanels } from './panels.ts';

const ON_TOP = 9;
const material = new THREE.MeshBasicMaterial({
  color: '#e0662a',
  depthTest: false,
  transparent: true,
  toneMapped: false,
});
const marks = new THREE.Group<THREE.Object3DEventMap>();
scene.add(marks);
let firstPoint: THREE.Vector3 | null = null;

export const isMeasuring = () => state.measuring && state.mode !== 'card';

function addMark(geometry: THREE.BufferGeometry, position: THREE.Vector3) {
  const mark = new THREE.Mesh(geometry, material);
  mark.position.copy(position);
  mark.renderOrder = ON_TOP;
  marks.add(mark);
  return mark;
}

const addPoint = (position: THREE.Vector3) =>
  addMark(new THREE.SphereGeometry(isOutside() ? 0.06 : 0.018, 16, 12), position);

function addLine(from: THREE.Vector3, to: THREE.Vector3) {
  const thickness = isOutside() ? 0.02 : 0.007;
  const line = addMark(
    new THREE.CylinderGeometry(thickness, thickness, from.distanceTo(to), 8),
    from.clone().lerp(to, 0.5),
  );
  const direction = to.clone().sub(from).normalize();
  line.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), direction);
}

export function resetMeasurement() {
  firstPoint = null;
  for (const mark of marks.children) if (mark instanceof THREE.Mesh) mark.geometry.dispose();
  marks.clear();
  byId('stop-measuring').hidden = !isMeasuring();
  document.body.classList.toggle('measuring', isMeasuring());
  if (isMeasuring()) showNotice('Tap the first point');
  else hideNotice();
}

export function measureAt(point: THREE.Vector3) {
  if (firstPoint) {
    addPoint(point);
    addLine(firstPoint, point);
    showNotice(formatDistance(firstPoint.distanceTo(point)));
    firstPoint = null;
  } else {
    resetMeasurement();
    firstPoint = point.clone();
    addPoint(point);
    showNotice('Now tap the second point');
  }
  wake();
}

function setMeasuring(isOn: boolean) {
  state.measuring = isOn;
  closePanels();
  resetMeasurement();
  wake();
}

export function setUpTapeMeasure() {
  byId('measure-button').onclick = () => setMeasuring(true);
  byId('stop-measuring').onclick = () => setMeasuring(false);
}
