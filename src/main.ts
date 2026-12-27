import { Vector3 } from 'three';
import './rendering/tone-mapping.ts';
import { DEFAULT_DESIGN } from './config/designs.ts';
import { prefersReducedMotion } from './config/quality.ts';
import { ROOMS } from './config/rooms.ts';
import { finishLoading } from './loading/progress.ts';
import { isFlying, rotationLookingAt, startFlight } from './navigation/flight.ts';
import { setUpKeyboard } from './navigation/keyboard.ts';
import { openRoomCard, setUpModeButtons, startWalking, visitRoom } from './navigation/modes.ts';
import { orbit, resetOutsideCamera } from './navigation/orbit.ts';
import { ignoreCurrentTap, isPointerDown, setUpPointer } from './navigation/pointer.ts';
import { OUTSIDE_TARGETS } from './navigation/viewpoints.ts';
import { placeAt, rebuildWalkGrid } from './navigation/walker.ts';
import { draw } from './rendering/draw.ts';
import { keepAwakeWhile, step, wake } from './rendering/frame-loop.ts';
import { camera, renderer, scene } from './rendering/stage.ts';
import { layoutView } from './rendering/viewport.ts';
import { captureZoneReflections } from './rendering/zone-reflections.ts';
import { fetchFirstVisit } from './scene/home-files.ts';
import { showDesign } from './scene/home.ts';
import { applyLight } from './scene/lighting.ts';
import { updateFurniture } from './scene/visibility.ts';
import { outsideMode, state } from './state.ts';
import { setUpAbout } from './ui/about.ts';
import { byId } from './ui/dom.ts';
import {
  markRequestedDesign,
  prepareDayView,
  refreshMovie,
  setUpHomeSwitches,
} from './ui/home-switches.ts';
import { setUpJoystick } from './ui/joystick.ts';
import { drawMiniMap, toggleMiniMap } from './ui/mini-map.ts';
import { closePanels, setUpPanels } from './ui/panels.ts';
import { setUpRoomButtons } from './ui/room-dots.ts';
import { setUpTapeMeasure } from './ui/tape-measure.ts';
import { takeThumbnails } from './ui/thumbnails.ts';
import { watchForNewVersion } from './updates/new-version.ts';
import { saveFilesForNextVisit } from './updates/saved-files.ts';

const ARRIVAL = { turn: -0.7, distance: 1.45, seconds: 2.8 };

function setUpControls() {
  setUpRoomButtons({
    onListRoom(id) {
      closePanels();
      visitRoom(id);
    },
    onDot: openRoomCard,
  });
  setUpPointer();
  setUpPanels({ onDismiss: ignoreCurrentTap });
  setUpKeyboard();
  setUpJoystick();
  setUpModeButtons();
  setUpHomeSwitches();
  setUpTapeMeasure();
  setUpAbout();
  byId('map-switch').onclick = toggleMiniMap;
}

async function prepareHome() {
  await fetchFirstVisit();
  await showDesign(DEFAULT_DESIGN);
  rebuildWalkGrid();
  drawMiniMap({ onRoom: visitRoom });
  applyLight();
  updateFurniture();
  refreshMovie();
  captureZoneReflections(2);
  markRequestedDesign(DEFAULT_DESIGN);
  takeThumbnails();
}

function flyIn() {
  const target = OUTSIDE_TARGETS.overview;
  const to = { position: camera.position.clone(), rotation: camera.quaternion.clone() };
  const start = to.position
    .clone()
    .sub(target)
    .applyAxisAngle(new Vector3(0, 1, 0), ARRIVAL.turn)
    .multiplyScalar(ARRIVAL.distance)
    .add(target);
  orbit.enabled = false;
  camera.position.copy(start);
  camera.quaternion.copy(rotationLookingAt(start, target));
  startFlight({
    to,
    seconds: ARRIVAL.seconds,
    onArrival() {
      orbit.enabled = true;
      orbit.update();
    },
  });
}

function onResize() {
  layoutView();
  const mode = outsideMode();
  if (mode && !isFlying()) resetOutsideCamera(mode);
  wake();
}

function showHome() {
  resetOutsideCamera('overview');
  orbit.addEventListener('change', wake);
  addEventListener('resize', onResize);
  layoutView();
  draw();
  if (!prefersReducedMotion) flyIn();
  wake();
  finishLoading();
  window.pageRecovery.finish();
}

async function prepareNextVisit() {
  if (import.meta.env.PROD) watchForNewVersion();
  await prepareDayView();
  if (import.meta.env.PROD) await saveFilesForNextVisit();
}

function exposeForTests() {
  window.walkthrough = {
    state,
    renderer,
    scene,
    camera,
    draw,
    standAt(stand, lookAt) {
      if (state.mode !== 'walk') startWalking(ROOMS[0].id);
      placeAt(stand, lookAt);
      step(0.001);
      draw();
    },
  };
}

try {
  setUpControls();
  keepAwakeWhile(isPointerDown);
  await prepareHome();
  showHome();
  exposeForTests();
  prepareNextVisit();
} catch (error) {
  console.error(error);
  window.pageRecovery.retry();
}
