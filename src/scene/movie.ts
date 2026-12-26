import * as THREE from 'three';
import { planToWorld } from '../config/plan.ts';
import { scene } from '../rendering/stage.ts';
import { state } from '../state.ts';
import { loadedDesigns } from './home-files.ts';

const LIVING_WALL = planToWorld(301, 0).x + 0.092;
const SOFA_WALL = planToWorld(719, 0).x;

const picture = new THREE.Mesh(
  new THREE.PlaneGeometry(2.214, 1.245),
  new THREE.MeshBasicMaterial({
    transparent: true,
    toneMapped: false,
    polygonOffset: true,
    polygonOffsetFactor: -2,
    polygonOffsetUnits: -2,
  }),
);
picture.name = 'movie-picture';
picture.rotation.y = Math.PI / 2;
picture.position.set(LIVING_WALL + 0.004, 1.5225, -7.5);

const lens = new THREE.Mesh(
  new THREE.CircleGeometry(0.024, 24),
  new THREE.MeshBasicMaterial({ color: '#f4f8ff', toneMapped: false }),
);
lens.rotation.y = -Math.PI / 2;
lens.position.set(SOFA_WALL - 0.355, 1.732, -7.44);

const projection = new THREE.Group();
projection.add(picture, lens);
projection.visible = false;
scene.add(projection);

export const isMovieAvailable = () =>
  Boolean(loadedDesigns[state.design]?.movie) && state.furnitureIn;

export function updateMovie() {
  const movie = loadedDesigns[state.design]?.movie;
  if (movie && picture.material.map !== movie) {
    picture.material.map = movie;
    picture.material.needsUpdate = true;
  }
  projection.visible = isMovieAvailable() && state.movieOn;
}

export function setMovieBrightness(evening: number) {
  picture.material.opacity = 0.5 + 0.46 * evening;
}
