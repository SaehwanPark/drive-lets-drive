import { SeededRng, lerp } from '../shared/math';
import type { Track } from '../shared/circuit/track';
import { offset } from './circuit-location';
import { earthwork, type Plot, type Earthwork } from './eifel-inlay';
import {
  edge,
  foot,
  spur,
  loft,
  ash,
  western,
  distance,
  inside,
  farmland,
  bocksberg,
} from './hohe-map';
import { join, along, type Field, type Give, type Local } from './hohe-fence';

function ruts(line: readonly Plot[], field: Field, bed: Earthwork) {
  // The vegetation survives between the wheel marks. Only the worn
  // margins change heading at a junction, where the two ruts run together.
  for (let i = 1; i < line.length; i++) {
    const [a, b] = line[i - 1]!,
      [c, d] = line[i]!;
    const len = Math.hypot(c - a, d - b);
    const nx = (d - b) / len,
      nz = (a - c) / len;
    const count = Math.ceil(len / 5.7);
    const at = (k: number, u: number): Plot => {
      const t = k / count;
      const x = lerp(a, c, t),
        z = lerp(b, d, t);
      const shift = u + 0.113 * Math.sin(x * 0.37 + z * 0.127);
      return [x + nx * shift, z + nz * shift];
    };
    for (let k = 0; k < count; k++) {
      const [x, z] = at(k, 0.01);
      if (field.closest(x, z).d < 16 || !Number.isFinite(field.ground(x, z))) continue;
      const mark = (l: number, r: number, tint: number, lift: number) =>
        bed.quad(at(k, l), at(k, r), at(k + 1, r), at(k + 1, l), tint, lift);
      mark(-1.72, 1.72, 0x918957, 0.017);
      mark(-1.04, -0.45, 0xc2b18d, 0.033);
      mark(0.47, 1.06, 0xbcae89, 0.033);
    }
  }
}

function storage(field: Field, give: Give, bed: Earthwork) {
  const [x, z] = loft;
  const y = field.ground(x, z);
  const a = -0.846,
    b = -0.533;
  const frame: Local = (u, h, v) => [x + a * u + b * v, y + h - 0.126, z + b * u - a * v];
  give('Hayloft', frame);
  give('Ironwork', frame);
  const apron = (u: number, v: number): Plot => {
    const [x, , z] = frame(u, 0, v);
    return [x, z];
  };
  bed.quad(apron(-3, 5.28), apron(-3, -5.46), apron(-9, -4.46), apron(-10, 6.67), 0x998659);
  ruts([apron(-8, -0.43), [-1957, 1794]], field, bed);
  // One individually framed hinged gate flanking the working yard.
  const a0 = apron(-8.39, 5.83),
    b0 = apron(-4.39, 5.83);
  const frame2 = join(a0, b0, 4, field);
  give('FiveBar', frame2);
  give('Hinges', frame2);
  for (let i = 0; i < 7; i++) {
    const s = -8.39 - 3.5 * i;
    const barrier = join(apron(s - 3.5, 5.83), apron(s, 5.83), 3.5, field);
    give('SplitPost', barrier);
    give('Tension', barrier);
  }
}

export function harvest(track: Track, field: Field, give: Give) {
  const bed = earthwork(field);
  for (const path of [edge, foot, spur]) ruts(path, field, bed);
  storage(field, give, bed);
  along(field, track, give, bed);
  const rng = new SeededRng(5871);
  for (const [from, to, d, step] of [
    [576, 611, 24, 5],
    [639, 659, 31, 4],
    [812, 836, 39, 6],
    [918, 948, -19, 7],
    [1018, 1033, 33, 4],
    [1107, 1131, 36, 5],
  ] as const) {
    for (let i = from; i < to; i += step) {
      const [x, , z] = offset(track.points[i]!, d + rng.range(-2, 2), 0, rng.range(-1.24, 1.57));
      if (
        field.closest(x, z).d < 12 ||
        !inside(x, z, farmland) ||
        inside(x, z, bocksberg) ||
        [edge, foot, spur, ash, western].some((path) => distance(x, z, path) < 6)
      )
        continue;
      const s = rng.range(0.8, 1.18),
        h = rng.range(0.95, 1.151);
      const rx = s * Math.cos(i),
        rz = s * Math.sin(i);
      give(
        'Windrow',
        (u, y, v) => {
          const a = x + u * rx + v * rz,
            b = z + u * rz - v * rx;
          return [a, field.ground(a, b) + y * h, b];
        },
        0xfff4df,
        rng.range(0.86, 1.167),
      );
    }
  }
  return bed.build();
}
