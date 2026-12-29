import type { Track } from '../shared/circuit/track';
import { cutLast } from '../shared/haruna-section';
import { smoothstep } from '../shared/math';

// The scenery crosses the old joint. Physics, audio and the chase camera
// keep using the original bend boundaries in shared/haruna-section.
export const openingEnd = 2223;
export function beyondBend(track: Track, segment: number) {
  const i = track.direction === 'reverse' ? track.points.length - 2 - segment : segment;
  return i >= cutLast && i < openingEnd;
}

export function aboveValley(i: number) {
  const start = smoothstep(2077, 2086, i) * smoothstep(2103, 2092, i);
  const pass = smoothstep(2146, 2167, i) * smoothstep(2216, 2200, i);
  return Math.max(start * 0.61, pass);
}
