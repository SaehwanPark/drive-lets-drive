import { SeededRng, lerp } from '../shared/math';
import type { Track } from '../shared/circuit/track';
import type { Point } from './mesh-batch';
import type { relief } from './circuit-relief';
import { offset } from './circuit-location';
import { carpark, promenade, visitorCourt } from './ahr-lands';
import { earthwork, type Plot } from './eifel-inlay';

export type Field = ReturnType<typeof relief>;
export type Local = (x: number, h: number, z: number) => Point;
export type Put = (
  key: 'Tourer' | 'TourGlass' | 'Handrail' | 'Entry' | 'EntryGlass' | 'EntryLamp',
  frame: Local,
  tint?: number,
  scale?: number,
) => void;

export function level(
  field: Field,
  x: number,
  z: number,
  rx: number,
  rz: number,
  halfWidth: number,
  halfLength: number,
): Local {
  const at = (u: number, v: number) => field.ground(x + rx * u + rz * v, z + rz * u - rx * v);
  const across = (at(halfWidth, 0) - at(-halfWidth, 0)) / (2 * halfWidth);
  const along = (at(0, halfLength) - at(0, -halfLength)) / (2 * halfLength);
  // The parked car stays rigid on the mean plane through its four tyre patches.
  const y =
    (at(-halfWidth, -halfLength) +
      at(-halfWidth, halfLength) +
      at(halfWidth, -halfLength) +
      at(halfWidth, halfLength)) *
    0.25;
  return (u, h, v) => [x + rx * u + rz * v, y + h + u * across + v * along, z + rz * u - rx * v];
}

export function ways(track: Track, field: Field, put: Put) {
  const earth = earthwork(field),
    rng = new SeededRng(41693);
  const path = (a: Plot, b: Plot, width: number, colour: number, lift = 0.018) => {
    const dx = b[0] - a[0],
      dz = b[1] - a[1];
    const k = (0.5 * width) / Math.hypot(dx, dz);
    const at = ([x, z]: Plot, s: number): Plot => [x + dz * s * k, z - dx * s * k];
    earth.quad(at(a, -1), at(a, 1), at(b, 1), at(b, -1), colour, lift);
  };
  // At Schwedenkreuz the access path follows the thin strip of cover,
  // then peels off into a field. Only the path and rail are approximated.
  for (let k = 1; k < promenade.length; k++) {
    const a = promenade[k - 1]!,
      b = promenade[k]!;
    path(a, b, 4.24, 0x797142);
    path(a, b, 2.98, 0xa59978, 0.039);
  }
  path([-1513, -1907], [-1450, -1923], 2.31, 0x938663, 0.041);
  // Detached roadside, including the thin verge on each side. Never
  // paint across the racing line or turn it into a second drivable route.
  for (let i = 5631; i < 6110; i += 4) {
    const across = (s: number) => {
      const p = track.points[s]!;
      return (d: number): Plot => [p.x + p.rx * d, p.z + p.rz * d];
    };
    const strip = (d: number) => -35.9 + 1.91 * Math.sin(d * 0.044);
    const a = across(i),
      b = across(i + 4),
      u = strip(i),
      v = strip(i + 4);
    function band(d: number, r: number, c: number) {
      earth.quad(a(u + d), a(u + r), b(v + r), b(v + d), c);
    }
    band(-5.36, -4.21, 0x7e8050);
    band(-4.21, 4.21, 0x535758);
    band(4.21, 5.11, 0x8d8b5e);
    path(a(u - 3.74), b(v - 3.74), 0.132, 0xb6b9a1, 0.042);
    path(a(u + 3.74), b(v + 3.74), 0.132, 0xb6b9a1, 0.042);
    if ((i - 5631) % 8 === 0)
      path(a(u), [(a(u)[0] + b(v)[0]) * 0.5, (a(u)[1] + b(v)[1]) * 0.5], 0.147, 0xbbb99e, 0.042);
  }
  for (const [lo, hi, side, dist] of [
    [201, 245, 1, 18],
    [942, 992, 1, 17],
    [2278, 2302, 1, 16],
    [4448, 4470, -1, 29],
    [4612, 4639, 1, 16],
    [5825, 5870, 1, 18],
  ] as const) {
    for (let k = lo; k < hi; k++) {
      const here = track.points[k]!,
        other = track.points[k + 1]!;
      const at = (i: number): Plot => {
        const [x, , z] = offset(track.points[i]!, side * dist, 0);
        return [x, z];
      };
      const a = at(k),
        b = at(k + 1);
      if (field.closest(...a).d < 5.9 || field.closest(...b).d < 5.9) continue;
      const post: Local = (x, h, z) => {
        const f = z / 3.11 + 0.5;
        const u = lerp(a[0] + side * here.rx * x, b[0] + side * other.rx * x, f),
          v = lerp(a[1] + side * here.rz * x, b[1] + side * other.rz * x, f);
        return [u, field.ground(u, v) + h, v];
      };
      put('Handrail', post);
    }
  }
  const colour = [0xe2e0d9, 0x58606c, 0x50799d, 0xcdc9b8, 0x992e19, 0x728385, 0x273544];
  function parked(x: number, z: number, a: number) {
    const frame = level(field, x, z, Math.cos(a), -Math.sin(a), 0.823, 1.428);
    // Settle the rigid body until every tyre meets the gravel, rejecting
    // uneven pitches that would bury the opposite tyre in a cross rut.
    const gaps = [];
    for (const side of [-0.823, 0.823])
      for (const axle of [-1.408, 1.448]) {
        const [u, y, v] = frame(side, -0.004, axle);
        gaps.push(y - field.ground(u, v) - 0.018);
      }
    const gap = Math.max(...gaps);
    if (gap - Math.min(...gaps) > 0.024) return;
    const use: Local = (x, h, z) => frame(x, h - gap, z);
    put('Tourer', use, colour[Math.floor(rng.next() * colour.length)]!);
    put('TourGlass', use, 0xffffff, rng.range(0.8, 1.26));
  }
  // The gravel parking shelf flares to the east after the Brünnchen footpath.
  const plot = (q: Plot[], c: number) => earth.quad(q[0]!, q[1]!, q[2]!, q[3]!, c);
  plot(carpark, 0xa6a292);
  path([4203, -3739], [4185, -3774], 4.2, 0xa69a7d, 0.038);
  path([4185, -3774], [4155, -3787], 2.2, 0xa69a7d, 0.039);
  for (const x of [4211, 4237, 4250]) {
    for (const d of [-0.82, 0.79])
      path([x + d, -3729], [x + d + 0.65, -3664], 0.4, 0x888675, 0.045);
  }
  for (const [y, angle, count] of [
    [-3721, 0.16, 10],
    [-3693, 0.031, 14],
    [-3669, 0.081, 12],
  ] as const)
    for (let i = 0; i < count; i++) {
      if (rng.next() < 0.36) continue;
      parked(
        4204 + i * 3.47 + rng.range(-0.31, 0.31),
        y + i * 3.47 * angle + rng.range(-0.93, 0.82),
        -angle + rng.range(-0.09, 0.09) + (rng.next() < 0.5 ? Math.PI : 0),
      );
    }
  plot(visitorCourt, 0x777775);
  const at = level(field, 1317, -1167, -0.504, -0.864, 4.3, 8.4);
  const [x, y, z] = at(0, 0, 0);
  const building: Local = (u, h, v) => [
    x - 0.504 * u - 0.864 * v,
    y + h,
    z - 0.864 * u + 0.504 * v,
  ];
  put('Entry', building);
  put('EntryGlass', building);
  put('EntryLamp', building, 0xffffff, 0.49);
  for (let k = -3; k <= 3; k++) {
    if (k === -1 || k === 2) continue;
    const [u, , v] = at(-14, 0, k * 4.16);
    parked(u, v, 0.56 + rng.range(-0.14, 0.12));
  }
  return earth.build();
}
