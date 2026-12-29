import elevations from '../data/generated/haruna-bend.json';
import opening from '../data/generated/haruna-opening.json';
import { openingEnd } from './haruna-opening';
import type { Station, Track } from '../shared/circuit/track';
import { cutFirst, cutLast } from '../shared/haruna-section';
import { clamp01, smoothstep as ramp } from '../shared/math';

// D15 resampled in tools/haruna/shoulders.py, relative to the same datum
// as the centreline. The road and its two shoulders keep their own heights.
export function elevation(x: number, z: number, grid = elevations) {
  const { west, north, step, centimetres: rows } = grid;
  const u = (x - west) / step,
    v = (z - north) / step;
  const i = Math.floor(u),
    j = Math.floor(v);
  function row(k: number) {
    const pair = rows[k]!;
    return pair[i]! * (i + 1 - u) + pair[i + 1]! * (u - i);
  }
  return (row(j) * (j + 1 - v) + row(j + 1) * (v - j)) * 0.01;
}

export function containsBend(x: number, z: number) {
  return x >= 408 && x <= 800 && z >= -608 && z <= -312;
}

// A local projection for scenery only. Never query the gameplay locator or
// its mutable last segment. The landscape always receives downhill stations.
function project({ points }: Track, start: number, end: number, from: number, to: number) {
  const legs: { a: Station; dx: number; dz: number; dy: number; inverse: number; i: number }[] = [];
  for (let i = from; i < to; i++) {
    const a = points[i]!,
      b = points[i + 1]!;
    const dx = b.x - a.x,
      dz = b.z - a.z;
    const inverse = 1 / (dx * dx + dz * dz);
    legs.push({ a, dx, dz, inverse, dy: b.y - a.y, i });
  }
  return (x: number, z: number) => {
    let best = Infinity,
      other = Infinity,
      height = 0,
      index = 0,
      side = 1;
    for (const { a, dx, dz, inverse, dy, i } of legs) {
      const u = x - a.x,
        v = z - a.z;
      const t = clamp01((u * dx + v * dz) * inverse);
      const d = (u - t * dx) ** 2 + (v - t * dz) ** 2;
      if (i < start || i >= end) {
        other = Math.min(other, d);
      } else if (d < best) {
        best = d;
        index = i + t;
        height = a.y + t * dy;
        side = v * dx - u * dz < 0 ? -1 : 1;
      }
    }
    const radius = Math.sqrt(best);
    const outskirts = Math.sqrt(other);
    return { index, side, height, gap: radius - 4, outskirts };
  };
}

export function surveyBend(track: Track) {
  const cross = project(track, cutFirst, cutLast, cutFirst - 29, cutLast + 29);
  return (x: number, z: number) => {
    const section = cross(x, z);
    const { index, gap, outskirts } = section;
    const radius = gap + 4;
    // Keep the old cuts well beyond both end joints. Do not let a nearest-
    // arm switch cut a seam through the saddle between the two legs.
    const collar = ramp(0, 3, Math.min(index - cutFirst, cutLast - index)) * ramp(20, 8, radius);
    const reach =
      ramp(74, 42, radius) *
      Math.max(collar, ramp(11, 27, outskirts)) *
      ramp(0, 12, Math.min(x - 408, 800 - x, z + 608, -312 - z));
    return { ...section, reach };
  };
}

export function containsOpening(x: number, z: number) {
  return x >= 280 && x <= 616 && z >= -936 && z <= -472;
}

export function surveyOpening(track: Track) {
  // Include the previous loop and the next two legs in the clearance
  // query. The lower road doubles back almost parallel to this shoulder.
  const cross = project(track, cutLast, openingEnd, cutFirst, openingEnd + 190);
  return (x: number, z: number) => {
    if (!containsOpening(x, z)) return;
    const section = cross(x, z);
    const { index, gap, outskirts } = section;
    const joint = ramp(0, 2.4, index - cutLast) * ramp(0, 4, openingEnd - index);
    const collar = joint * ramp(15, 6, gap);
    const boundary = ramp(0, 11, Math.min(x - 280, 616 - x, z + 936, -472 - z));
    const reach = boundary * ramp(60, 36, gap) * Math.max(collar, ramp(10, 16, outskirts));
    return { ...section, reach };
  };
}
export type CrossSection = ReturnType<ReturnType<typeof surveyBend>>;

// Heights above the outer edge of the drain. Short battered sections step
// down with the measured ridge. The tip and the inside of the loop stay open.
export function retaining(i: number, side: number) {
  if (side > 0) {
    const face = ramp(1889, 1896, i) * ramp(1934, 1924, i);
    const rock = ramp(1951, 1957, i) * ramp(1973, 1965, i);
    return (
      face * (4.42 + 1.21 * Math.cos((i - 1908) * 0.137) + 0.41 * Math.sin(i * 0.37)) +
      rock * (1.77 + 0.29 * Math.cos(i * 0.48))
    );
  }
  if (i >= cutLast) {
    const gully = ramp(2074, 2081, i) * ramp(2101, 2094, i);
    const spur = ramp(2126, 2131, i) * ramp(2148, 2141, i);
    const bench = ramp(2156, 2161, i) * ramp(2177, 2171, i);
    const inside = ramp(2191, 2199, i) * ramp(2221, 2215, i);
    return (
      gully * (1.04 + 0.26 * Math.sin(i * 0.41)) +
      spur * (2.61 + 0.34 * Math.sin(i * 0.77)) +
      bench * (1.94 + 0.36 * Math.sin(i * 0.41)) +
      inside * (0.83 + 0.24 * Math.cos(i * 0.58))
    );
  }
  return (
    ramp(2008, 2022, i) *
    ramp(2069, 2062, i) *
    (1.66 + 0.37 * Math.sin(i * 0.26) + 0.19 * Math.sin(i * 0.74))
  );
}

export function cutGrade(x: number, z: number, section: CrossSection, extension = false) {
  const { index, side, height, gap } = section;
  const skirting = height - 0.074;
  // A half-metre cell can extend across the whole corner diagonal.
  if (gap < 0.74) return skirting;
  const rock =
    0.17 * Math.sin(x * 1.27 + 0.62 * z) * Math.cos(z * 0.78) +
    0.095 * Math.sin(2.64 * x - 1.74 * z) +
    0.046 * Math.sin(x * 6.13 + z * 4.82);
  const target = elevation(x, z, extension ? opening : elevations) + rock * ramp(1.3, 4, gap);
  const wall = retaining(index, side);
  // Thin ledges break out above the wall, then sink into the surveyed
  // crossfall. Erosion cuts through the bank behind the low inside curb.
  const seam = Math.sin(index * 0.77 + gap * 0.43) + 0.49 * Math.sin(index * 2.11 - gap);
  const bench = ramp(1.2, 2.1, gap) * ramp(6.8, 3.1, gap);
  const ledge = ramp(0.45, 1.48, wall) * bench * (0.33 * seam + 0.26);
  const knoll =
    side < 0
      ? ramp(1967.6, 1968.3, index) *
        ramp(1997.4, 1996.6, index) *
        ramp(0.74, 1.24, gap) *
        ramp(3.6, 1.4, gap) *
        (0.59 + 0.19 * seam)
      : 0;
  const crown = wall * ramp(0.74, 1.37 + wall * 0.39, gap) + knoll;
  const weight = ramp(0.74 + wall * 0.29, 3.82 + wall * 0.55, gap);
  return (skirting + crown) * (1 - weight) + target * weight + ledge;
}

// A low cut in the shrubs keeps both sides of the route shield, the
// chevrons and the convex glass clear. Keep the overstorey unpruned.
export function signClearance(i: number, side: number, gap: number) {
  if (side < 0) return 1;
  const shield = ramp(3.27, 1.63, Math.abs(i - 1953));
  const board = Math.min(
    Math.abs(i - 1974),
    Math.abs(i - 1977),
    Math.abs(i - 1981),
    Math.abs(i - 1985),
    Math.abs(i - 1988),
  );
  const open = Math.max(shield, ramp(1.52, 0.75, board)) * ramp(3.61, 2.27, gap);
  return 1 - 0.811 * open;
}
