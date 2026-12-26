import { Matrix4, Quaternion, Vector3 } from 'three';
import { prefersReducedMotion } from '../config/quality.ts';
import { camera } from '../rendering/stage.ts';
import type { CameraPose } from '../types.ts';

const UP = new Vector3(0, 1, 0);
interface FlightPlan {
  to: CameraPose;
  seconds: number;
  onArrival: () => void;
}

interface Flight extends FlightPlan {
  from: CameraPose;
  progress: number;
}

let flight: Flight | null = null;

const smooth = (amount: number) => amount * amount * (3 - 2 * amount);

export const isFlying = () => flight !== null;
export const rotationLookingAt = (position: Vector3, target: Vector3) =>
  new Quaternion().setFromRotationMatrix(new Matrix4().lookAt(position, target, UP));

export function startFlight({ to, seconds, onArrival }: FlightPlan) {
  flight = {
    progress: 0,
    seconds,
    onArrival,
    from: { position: camera.position.clone(), rotation: camera.quaternion.clone() },
    to,
  };
}

export function cancelFlight() {
  flight = null;
}

function land({ onArrival }: Flight) {
  flight = null;
  onArrival();
}

export function finishFlightNow() {
  if (!flight) return;
  camera.position.copy(flight.to.position);
  camera.quaternion.copy(flight.to.rotation);
  land(flight);
}

export function advanceFlight(seconds: number) {
  if (!flight) return;
  const { from, to } = flight;
  flight.progress = prefersReducedMotion
    ? 1
    : Math.min(1, flight.progress + seconds / flight.seconds);
  const amount = smooth(flight.progress);
  camera.position.lerpVectors(from.position, to.position, amount);
  camera.quaternion.slerpQuaternions(from.rotation, to.rotation, amount);
  if (flight.progress >= 1) land(flight);
}
