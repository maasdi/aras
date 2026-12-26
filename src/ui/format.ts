const METRES_PER_INCH = 0.0254;
const MINUTES_PER_STEP = 5;

export function formatClock(hour: number) {
  const minutes = Math.round((hour * 60) / MINUTES_PER_STEP) * MINUTES_PER_STEP;
  const wholeHour = Math.floor(minutes / 60);
  const paddedMinutes = String(minutes % 60).padStart(2, '0');
  return `${wholeHour % 12 || 12}:${paddedMinutes} ${wholeHour < 12 ? 'AM' : 'PM'}`;
}

export function formatDistance(metres: number) {
  const inches = Math.round(metres / METRES_PER_INCH);
  return `About ${metres.toFixed(2)} m (${Math.floor(inches / 12)} ft ${inches % 12} in)`;
}
