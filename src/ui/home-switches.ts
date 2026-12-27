import { daylightAt } from '../config/daylight.ts';
import { DESIGNS, DESIGN_IDS } from '../config/designs.ts';
import { designSize, received } from '../loading/downloads.ts';
import { isFlying } from '../navigation/flight.ts';
import { rebuildWalkGrid, stepOutOfFurniture, walker } from '../navigation/walker.ts';
import { draw } from '../rendering/draw.ts';
import { wake } from '../rendering/frame-loop.ts';
import { updateSize } from '../rendering/viewport.ts';
import { captureZoneReflections } from '../rendering/zone-reflections.ts';
import { rememberChoice } from '../saved-choices.ts';
import { areAllDoorsOpen, setAllDoorsClosed, whenDoorsChange } from '../scene/doors.ts';
import { areFansAvailable } from '../scene/fans.ts';
import {
  areEmptyRoomsReady,
  fetchDayView,
  fetchDesign,
  fetchEmptyRoomLightmaps,
  isDayViewReady,
  isDesignReady,
} from '../scene/home-files.ts';
import { showDesign, updateLightmaps } from '../scene/home.ts';
import { applyLight } from '../scene/lighting.ts';
import { isMovieAvailable, updateMovie } from '../scene/movie.ts';
import { updateFurniture } from '../scene/visibility.ts';
import { isOutside, state } from '../state.ts';
import type { DesignId } from '../types.ts';
import { byId } from './dom.ts';
import { formatClock } from './format.ts';
import { hideNotice, showErrorNotice, showNotice } from './notice.ts';
import { closePanels } from './panels.ts';
import { describeCard } from './room-card.ts';
import { resetMeasurement } from './tape-measure.ts';
import { takeThumbnails } from './thumbnails.ts';

const REFLECTION_DELAY = 160;
const PROGRESS_INTERVAL = 120;

let isBusy = false;
let reflectionTimer: number | undefined;

const setPressed = (id: string, isPressed: boolean) =>
  byId(id).setAttribute('aria-pressed', String(isPressed));

function relight() {
  applyLight();
  clearTimeout(reflectionTimer);
  reflectionTimer = window.setTimeout(() => {
    captureZoneReflections();
    wake();
  }, REFLECTION_DELAY);
  wake();
}

function refreshMovie() {
  updateMovie();
  byId('movie-switch').hidden = !isMovieAvailable();
  setPressed('movie-switch', state.movieOn);
}

function refreshFanSwitch() {
  byId('fans-switch').hidden = !areFansAvailable();
  setPressed('fans-switch', state.fansOn);
}

function refreshHome() {
  rebuildWalkGrid();
  updateFurniture();
  refreshMovie();
  refreshFanSwitch();
  stepOutOfFurniture();
  resetMeasurement();
  relight();
}

function markRequestedDesign(id: DesignId) {
  state.requestedDesign = id;
  for (const designId of DESIGN_IDS)
    byId(`design-${designId}`).setAttribute('aria-current', String(designId === id));
  if (state.mode === 'card' && walker.visited) describeCard(walker.visited.roomId);
}

async function fetchWithProgress(id: DesignId) {
  const design = DESIGNS[id];
  const alreadyReceived = received();
  const showPercent = () => {
    const percent = Math.round(((received() - alreadyReceived) / designSize(design)) * 100);
    showNotice(`Setting up ${design.name}, ${Math.min(99, percent)}%`);
  };
  const timer = setInterval(showPercent, PROGRESS_INTERVAL);
  try {
    await fetchDesign(id);
  } finally {
    clearInterval(timer);
  }
}

async function whileBusy({ work, onError }: { work: () => Promise<void>; onError: () => void }) {
  if (isBusy) return;
  isBusy = true;
  try {
    await work();
  } catch (error) {
    console.error(error);
    onError();
  }
  isBusy = false;
}

function chooseDesign(id: DesignId) {
  if (id === state.design) return Promise.resolve();
  return whileBusy({
    async work() {
      markRequestedDesign(id);
      if (!isDesignReady(id)) await fetchWithProgress(id);
      await showDesign(id);
      rememberChoice({ design: id });
      updateSize();
      hideNotice();
      refreshHome();
      if (isOutside() && !isFlying()) takeThumbnails();
      draw();
      wake();
    },
    onError() {
      markRequestedDesign(state.design);
      showErrorNotice('That design could not load. Try again.');
    },
  });
}

function toggleFurniture() {
  return whileBusy({
    async work() {
      if (state.furnitureIn && !areEmptyRoomsReady(state.design)) {
        showNotice('Moving the furniture out');
        await fetchEmptyRoomLightmaps(state.design);
        hideNotice();
      }
      state.furnitureIn = !state.furnitureIn;
      rememberChoice({ furnitureIn: state.furnitureIn });
      updateLightmaps();
      setPressed('furniture-switch', state.furnitureIn);
      refreshHome();
    },
    onError() {
      showErrorNotice('The empty rooms could not load. Try again.');
    },
  });
}

let isDayViewComing = false;

export async function prepareDayView() {
  if (isDayViewComing || isDayViewReady()) return;
  isDayViewComing = true;
  try {
    await fetchDayView();
  } catch (error) {
    console.warn(error);
    return;
  } finally {
    isDayViewComing = false;
  }
  if (daylightAt(state.hour).evening < 1) relight();
}

function toggleLamps() {
  state.lampsOn = !state.lampsOn;
  rememberChoice({ lampsOn: state.lampsOn });
  setPressed('lamps-switch', state.lampsOn);
  relight();
}

function showDoorSwitch() {
  setPressed('doors-switch', areAllDoorsOpen());
  wake();
}

function toggleMovie() {
  state.movieOn = !state.movieOn;
  rememberChoice({ movieOn: state.movieOn });
  refreshMovie();
  wake();
}

function toggleFans() {
  state.fansOn = !state.fansOn;
  rememberChoice({ fansOn: state.fansOn });
  refreshFanSwitch();
  wake();
}

function showTime() {
  const clock = formatClock(state.hour);
  byId('clock').textContent = clock;
  byId('time-slider').setAttribute('aria-valuetext', clock);
}

function changeTime() {
  state.hour = Number(byId<HTMLInputElement>('time-slider').value);
  rememberChoice({ hour: state.hour });
  showTime();
  relight();
  prepareDayView();
}

/** Sets every switch to the choices that the home opens with. */
export function showChoices() {
  markRequestedDesign(state.design);
  setPressed('furniture-switch', state.furnitureIn);
  setPressed('lamps-switch', state.lampsOn);
  setPressed('doors-switch', areAllDoorsOpen());
  byId<HTMLInputElement>('time-slider').value = String(state.hour);
  showTime();
  refreshMovie();
  refreshFanSwitch();
}

export function setUpHomeSwitches() {
  for (const id of DESIGN_IDS)
    byId(`design-${id}`).onclick = () => {
      closePanels();
      chooseDesign(id);
    };
  byId('time-slider').oninput = changeTime;
  byId('lamps-switch').onclick = toggleLamps;
  byId('furniture-switch').onclick = toggleFurniture;
  byId('doors-switch').onclick = () => setAllDoorsClosed(areAllDoorsOpen());
  whenDoorsChange(showDoorSwitch);
  byId('movie-switch').onclick = toggleMovie;
  byId('fans-switch').onclick = toggleFans;
}
