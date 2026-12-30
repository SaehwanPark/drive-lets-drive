import * as THREE from 'three';
import { apronLift, wallFoot } from '../shared/circuit/gp-terrace';
import type { Track } from '../shared/circuit/track';
import { clamp, lerp, SeededRng, smoothstep } from '../shared/math';
import type { Survey } from './eifel-grid';
import { MeshBatch, type Point } from './mesh-batch';
import type { relief } from './circuit-relief';
import { posts, visit } from './gp-grounds';

export type Field = ReturnType<typeof relief>;
export type Local = (x: number, h: number, z: number) => Point;
export type Furnish = (part: 'Catchpit' | 'Rush' | 'Hay', at: Local, level: number) => void;

function station(track: Track, field: Field, survey: Survey, i: number, s: number, d: number) {
  const p = track.points[i]!;
  const foot = wallFoot(p, s, d);
  const y = foot.y + apronLift(d) + 0.45;
  const at = (r: number, h: number): Point => [foot.x + foot.rx * r, y + h, foot.z + foot.rz * r];
  // At a pinch the shoulder must stop short of the other road even when
  // the service route runs down the centre between the two GP straights.
  const reach = 5.94 + 1.68 * Math.sin(p.s * 0.042);
  const [x, , z] = at(reach, 0);
  const extent = clamp(reach + Math.min(0, field.closest(x, z).d - 2.5), 1.72, reach);
  const [u, , v] = at(extent, 0);
  const q = survey.sample(u, v)!;
  const root = field.ground(u, v);
  const traffic = posts.reduce<number>(
    (acc, [k, side]) => (side === s ? Math.max(acc, 1 - smoothstep(1, 6, Math.abs(i - k))) : acc),
    0,
  );
  const lip = 0.23 + 0.08 * Math.sin(p.s * 0.146);
  return {
    wet: q.wet,
    traffic,
    at,
    points: [
      at(0, 0),
      at(lip, -0.018),
      at(0.48, -0.064),
      at(0.93, -0.065),
      at(1.23, -0.024),
      at(1.53, 0.019 - 0.049 * traffic),
      at(extent, root - y - 0.215),
    ],
  };
}

function band(
  batch: MeshBatch,
  uv: number[],
  a: Point,
  b: Point,
  c: Point,
  d: Point,
  tint: number,
) {
  batch.quad(tint, a, b, c, d);
  for (const [x, y, z] of [a, b, c, a, c, d])
    uv.push((x * 0.87 + z * 0.49) / 3, (z * 0.87 - x * 0.49 + y * 0.43) / 3);
}

export function gpBanks(track: Track, field: Field, survey: Survey, furnish: Furnish) {
  const bank = new MeshBatch(),
    uv: number[] = [];
  const shade = new THREE.Color(),
    tan = new THREE.Color(0xb1976e),
    green = new THREE.Color(0x586b3d);
  const rng = new SeededRng(801);
  visit(track, (i, s, d, e, _, stand) => {
    if (stand) return;
    const a = station(track, field, survey, i, s, d);
    const b = station(track, field, survey, i + 1, s, e);
    const t = (a.traffic + b.traffic) / 2,
      wet = (a.wet + b.wet) / 2;
    const colors = [0x928578, 0x756b55, 0x544e3c, 0x77713f, 0x879348, 0x9ca850];
    for (const [j, c] of colors.entries()) {
      shade
        .setHex(c)
        .lerp(green, wet * (j > 2 ? 0.7 : 0.29))
        .lerp(tan, t * 0.86);
      shade.multiplyScalar(1 + 0.13 * Math.sin(i * 0.21 + j * 0.62) + rng.range(-0.043, 0.043));
      band(
        bank,
        uv,
        a.points[j]!,
        b.points[j]!,
        b.points[j + 1]!,
        a.points[j + 1]!,
        shade.getHex(),
      );
    }

    // Fit the channel and roots to the sloping section, not to the track
    // centre. Grates serve work pads and low pockets. Work pads stay bare.
    const local =
      (r: number, rise: number, width: number): Local =>
      (x, h, z) => {
        const u = a.at(r + x, h + rise),
          v = b.at(r + x, h + rise);
        const f = clamp(0.5 + z / width, 0.01, 0.99);
        return [lerp(u[0], v[0], f), lerp(u[1], v[1], f), lerp(u[2], v[2], f)];
      };
    if ((wet > 0.25 && i % 7 === 5) || (t > 0.89 && a.traffic === 1 && b.traffic < 1) || i === 768)
      furnish('Catchpit', local(0.705, -0.048, 3.2), 0.93);
    if (t < 0.15 && rng.next() < 0.07 + 0.27 * wet + 0.14 * Math.sin(i * 0.24 + s))
      furnish(wet > 0.21 ? 'Rush' : 'Hay', local(1.43, 0.005, 3.38), rng.range(0.75, 1.13));
  });
  const geometry = bank.build();
  geometry.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  return geometry;
}
