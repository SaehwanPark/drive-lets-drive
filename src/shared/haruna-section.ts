import type { Track } from './circuit/track';

// Station numbers always address the downhill survey, even in an uphill run.
export const cutFirst = 1889,
  cutLast = 2069,
  cutMirror = 1981;
export function hasCut(track: Track) {
  return (
    track.id === 'haruna' && track.version === 1 && !track.closed && track.points.length === 3235
  );
}
export function cutSegment(track: Track, i: number) {
  const segment = track.direction === 'reverse' ? track.points.length - 2 - i : i;
  return segment >= cutFirst && segment < cutLast;
}
export function escarpmentSide(i: number) {
  return i >= cutFirst && i < 1926 ? 1 : i >= 2021 && i < cutLast ? -1 : 0;
}
export function valleyBend(i: number) {
  return i >= 1964 && i < 1998;
}
