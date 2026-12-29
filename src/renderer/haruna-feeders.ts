import type { Track } from '../shared/circuit/track';
import { bankSide, meadowEnd, villageStart } from '../shared/haruna-districts';
import { lerp } from '../shared/math';
import { edge } from '../shared/circuit/ribbon';
import type { Hillside } from './haruna-earth';
import { offset } from './circuit-location';
import type { Point } from './mesh-batch';
import { StripMesh } from './haruna-sweep';

export type Placement = (x: number, y: number, z: number) => Point;
export const poleSites = [
  [1892, 2.9],
  [1905, 3.5],
  [1918, 3.46],
  [1931, 2.31],
  [1944, 2.43],
  [1957, 2.77],
  [1969, 2.27],
  [1977, 1.67],
  [1985, 1.93],
  [1994, 1.84],
  [2007, 1.78],
  [2020, 1.76],
  [2033, 2.61],
  [2046, 2.13],
  [2058, 2],
  [2066, 1.98],
  [2078, 1.61],
  [2090, 1.67],
  [2102, 2.63],
  [2114, 2.96],
  [2125, 2.15],
  [2138, 1.94],
  [2150, 1.66],
  [2160, 1.58],
  [2171, 1.63],
  [2183, 2.27],
  [2196, 1.93],
  [2209, 1.79],
  [2220, 1.85],
] as const;

export function linePoles({ points }: Track, hill: Hillside, full = false) {
  const sites: [number, number][] = [];
  function feed(first: number, end: number) {
    let i = first;
    while (i < end) {
      if (i <= end - 5) sites.push([i, bankSide(i) > 0 ? 1.88 : 1.64 + 0.22 * Math.cos(i * 0.37)]);
      let j = i + 13;
      const a = points[i]!;
      while (j > i + 5 && j < end && points[j]!.rx * a.rx + points[j]!.rz * a.rz < 0.86) j--;
      i = j;
    }
  }
  if (full) feed(meadowEnd + 6, poleSites[0][0]);
  for (const [i, d] of poleSites) sites.push([i, d]);
  if (full) feed(2228, villageStart + 4);
  return sites.map(([i, r]) => {
    const p = points[i]!;
    const [x, base, z] = offset(p, edge(p, 4) + r, 0);
    const local = i >= poleSites[0][0] && i <= poleSites[poleSites.length - 1]![0];
    const y = local
      ? hill.ground(x, z)
      : Math.max(hill.ground(x, z), base + (bankSide(i) > 0 ? 1.16 : -0.061));
    const at: Placement = (u, v, w) => [x + p.rx * u - p.rz * w, y + v, z + p.rz * u + p.rx * w];
    return { x, z, y, at, local };
  });
}

// Locations are an inference from S24 and M12. Fit each span between the
// insulators in the saved pole, allowing the two pole bases to differ in Y.
export function stringLines(sites: ReturnType<typeof linePoles>) {
  const mesh = new StripMesh();
  const cables = [
    [0, 10.872, 0, 0.013, 0.016, 0x383b3f],
    [-1.26, 10.002, 0.16, 0.014, 0.015, 0x323636],
    [1.26, 10.002, 0.16, 0.014, 0.015, 0x323636],
    [-0.65, 7.29, 0.16, 0.014, 0.022, 0x363836],
    [0.65, 7.29, 0.16, 0.014, 0.022, 0x363836],
    [0.47, 5.37, 0, 0.029, 0.019, 0x202623],
  ] as const;
  for (let i = 1; i < sites.length; i++) {
    for (const [u, v, w, r, d, tint] of cables) {
      const a = sites[i - 1]!.at(u, v, w),
        b = sites[i]!.at(u, v, w);
      const sag = Math.hypot(a[0] - b[0], a[2] - b[2]) * d;
      const points: Point[] = [];
      for (let k = 0; k <= 16; k++) {
        const t = k / 16;
        points.push([
          lerp(a[0], b[0], t),
          lerp(a[1], b[1], t) - sag * 4 * t * (1 - t),
          lerp(a[2], b[2], t),
        ]);
      }
      mesh.strand(points, r, tint, 5);
    }
  }
  return mesh.geometry();
}
