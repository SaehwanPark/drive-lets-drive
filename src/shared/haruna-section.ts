import type { Track } from './circuit/track';
import { smoothstep } from './math';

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

// Both the camera and soundscape enter and leave the same 29 m taper
// inside the measured bend. Use distance along the road, even uphill.
export function bendExposure(track: Track) {
  const { first, span, sign } = bendLengths(track);
  return (s: number) => {
    const at = sign * (s - first);
    return smoothstep(0, 29, Math.min(at, span - at));
  };
}

export function bendLengths({ direction, points }: Track) {
  const sign = direction === 'reverse' ? -1 : 1;
  const station = (i: number) => points[sign > 0 ? i : points.length - 1 - i]!.s;
  const first = station(cutFirst);
  return {
    first,
    sign,
    mirror: sign * (station(cutMirror) - first),
    span: sign * (station(cutLast) - first),
  };
}
