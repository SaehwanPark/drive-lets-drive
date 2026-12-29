import { SeededRng } from './math';
import type { Track } from './circuit/track';
import { bendLengths } from './haruna-section';
import { meadowEnd } from './haruna-districts';

// The irregular strip of binder seen by the driver and the crossing
// sensed by each wheel originate in the same drawing. Advance the seed
// through each saw cut so the rest of the asphalt keeps its own marks.
export function descentLayout(
  draw?: (
    s: number,
    length: number,
    outer: number,
    inner: number,
    waviness: number[],
    green: number,
  ) => void,
) {
  const rng = new SeededRng(80314);
  const patches = [];
  for (const [s, length, outer, inner] of [
    [24, 18, -3.49, -2.35],
    [99, 3.44, -3.31, -0.81],
    [166, 12, 1.87, 3.32],
    [193, 29, -3.38, -0.21],
    [241, 5.43, -3.39, -1.99],
    [291, 18.62, -3.42, -2.72],
    [366, 8.9, -2.93, -1.03],
    [416, 11.71, 2.73, 3.44],
  ] as const) {
    const waviness = [];
    for (let k = 0; k <= 31; k++)
      waviness.push(rng.range(-0.03, 0.03) + Math.sin(0.28 * k) * 0.046);
    const green = Math.floor(rng.range(76, 171));
    patches.push({ x: (outer + inner) * 0.5, half: (inner - outer) * 0.5, y: s, length, green });
    draw?.(s, length, outer, inner, waviness, green);
  }
  return { patches, rng };
}

// Offsets in metres, measured downhill from the start of the section.
// Keep drawing order and branches identical for the scuffs that follow.
// The soundscape only needs the outlines of resurfaced asphalt.
export function repairLayout(span: number, draw?: (line: number[], width: number) => void) {
  const rng = new SeededRng(25894);
  const patches = [];
  function fissure(x: number, y: number, a: number, n: number, fork: boolean) {
    const width = rng.range(0.007, 0.017);
    const path = draw ? [x, y] : undefined;
    let heading = a;
    for (let j = 0; j < n; j++) {
      const split = heading + rng.range(-0.83, 0.83);
      const d = rng.range(0.033, 0.184);
      x += d * Math.sin(split);
      y += d * Math.cos(split);
      heading = heading * 0.7 + a * 0.3 + rng.range(-0.28, 0.28);
      path?.push(x, y);
      if (fork && rng.next() < 0.04)
        fissure(x, y, a + rng.range(-1.46, 1.46), rng.range(3, 19), false);
    }
    if (path) draw?.(path, width);
  }
  for (let j = 0; j < 154; j++) {
    const x = rng.next() < 0.65 ? rng.range(1.95, 3.1) : rng.range(0.1, 2.57);
    fissure(
      x * (j % 2 ? 1 : -1),
      rng.range(0, span),
      rng.range(-0.41, 0.41),
      rng.range(8, 86),
      true,
    );
  }
  for (let j = 0; j < 17; j++) {
    const y = rng.range(6, span - 15);
    const side = j % 2 ? 1 : -1;
    const x = side * rng.range(0.63, 3.2);
    const half = rng.range(0.235, 0.63);
    const length = rng.range(0.81, 6.8);
    const green = Math.round(rng.range(81, 187));
    patches.push({ x, y, half, length, green });
  }
  return { patches, rng };
}

// Downhill station, length and lateral limits of the replacement binder.
// These are invented maintenance marks placed by crossfall and braking
// zone, in the physical frame of the road even when driven uphill.
export function routeLayout(track: Track) {
  const { first, sign } = bendLengths(track);
  const at = (i: number) =>
    sign * (track.points[sign > 0 ? i : track.points.length - 1 - i]!.s - first);
  const start = at(0);
  const patches = [
    [35, 1.18, -3.31, 3.15],
    [107, 6.1, -2.64, 0.24],
    [174, 17, -3.43, -2.16],
    [214, 9.77, 0.53, 3.19],
    [338, 1.8, -3.4, 3.06],
    [413, 8.76, -3.43, -1.64],
    [461, 28.23, 1.88, 3.31],
    [599, 10.1, 0.11, 3.04],
    [682, 16.7, -3.06, -2.28],
    [725, 2.3, -2.32, 2.19],
    [772, 8.87, -2.96, 0],
    [825, 4, -3.3, 0.53],
    [903, 11.18, -2.23, -0.74],
    [942, 26, 0.24, 3.22],
    [987, 7.03, -3, 0.04],
    [1010, 14, -0.44, 1.12],
    [1075, 6.21, -2.34, 0.14],
    [1128, 12.83, -1.42, 0.12],
    [1173, 3, -2.96, 1.17],
    [1264, 18.94, 0.66, 3.31],
    [1338, 11.09, -3.18, -2.11],
    [1386, 9.73, -2.3, 0.07],
    [1460, 17.52, 0.32, 3.17],
    [1508, 1.38, -3.11, 2.65],
    [1619, 29.02, -3.32, -1.15],
    [1657, 18.3, -0.12, 3.17],
    [1736, 5.92, 0.5, 2.1],
    [1819, 9.47, -3.25, -0.48],
    [1864, 12.88, -2.13, 0.12],
    [2230, 4.31, -2.71, 0.11],
    [2273, 7.98, 1.27, 3.03],
    [2337, 9.13, -3.1, 0.16],
    [2382, 7.33, -0.17, 3.26],
    [2440, 12.34, -3.06, -0.51],
    [2478, 22.4, 2.03, 3.37],
    [2510, 1.53, -3.17, 3.24],
    [2538, 8.81, 0.1, 2.64],
    [2631, 4.66, -2.57, 0.1],
    [2720, 17.09, -3.3, -1.09],
    [2796, 8.7, 0.31, 3.07],
    [2847, 30.11, -3.33, 0.11],
    [2908, 2.77, -2.16, 2.73],
    [2971, 7.27, 1.44, 3.05],
    [3046, 4.87, -2.9, 1.21],
    [3084, 13.86, -3, -0.12],
    [3137, 8.77, -1.2, 0.03],
    [3162, 12.07, -3.3, 0.72],
    [3198, 4.19, 0.34, 2.97],
    [3220, 2.4, -3, 3.02],
  ] as const;
  return {
    start,
    meadow: at(meadowEnd),
    end: at(track.points.length - 1),
    at,
    patches: patches.map(([i, length, left, right]) => ({
      x: (left + right) / 2,
      y: at(i),
      half: (right - left) / 2,
      length,
      green: 93 + ((i * 17) % 82),
    })),
  };
}
