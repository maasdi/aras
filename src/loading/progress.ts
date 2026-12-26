import { byId } from '../ui/dom.ts';

const STEPS = [
  { from: 99, text: 'Opening the front door' },
  { from: 78, text: 'Turning on the lights' },
  { from: 45, text: 'Placing the furniture' },
  { from: 0, text: 'Building the rooms' },
];

let finished = false;

export function showProgress(percent: number) {
  if (finished) return;
  byId('loading').style.setProperty('--p', String(percent / 100));
  byId('loading-bar').style.width = `${percent}%`;
  byId('loading-percent').textContent = `${percent}%`;
  const { text } = STEPS.find((step) => percent >= step.from) ?? STEPS[STEPS.length - 1];
  if (byId('loading-step').textContent !== text) byId('loading-step').textContent = text;
}

export function finishLoading() {
  showProgress(100);
  finished = true;
  byId('loading').classList.add('done');
}
